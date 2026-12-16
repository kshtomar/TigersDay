import gc
import os
from contextlib import contextmanager
from dataclasses import dataclass, replace
from itertools import islice
from multiprocessing import get_context
from multiprocessing.connection import wait

import numpy as np
import torch
from greenlet import getcurrent, greenlet

from ai.play import play
from game.constants import GAME_VECTOR_LENGTH

# games each worker keeps in flight; more fill bigger batches
GAMES = 8


@dataclass
class Network:
    # a shipped network, evaluated by its worker in batches
    index: int

    def predict(self, state):
        return getcurrent().parent.switch((self.index, state.vector))


# about 1.4x faster self-play than calling the network eagerly
def trace(network):
    traced = torch.jit.trace(network.eval(), torch.zeros(2, GAME_VECTOR_LENGTH), check_trace=False)
    return torch.jit.optimize_for_inference(traced)


@torch.inference_mode()
def evaluate(network, vectors):
    values, logits = network(torch.from_numpy(np.asarray(vectors, dtype=np.float32)))
    # whole-batch conversions, not per row, which cost more than a tenth of the forward pass
    return list(zip(values[:, 0].tolist(), logits.numpy()))


def worker(conn, cpu):
    if cpu is not None:
        os.sched_setaffinity(0, {cpu})
    torch.set_num_threads(1)
    # Trained weights decay into subnormals, which are ~10x slower on x86
    torch.set_flush_denormal(True)
    # Trees use weak parent links; scan for cycles once per run, not per leaf.
    gc.disable()
    while (networks := conn.recv()) is not None:
        networks = [trace(network) for network in networks]
        jobs = conn.recv()
        games, ready = {}, []
        while jobs or games:
            for index, (start, players, seed, cutoff) in jobs:
                games[index] = greenlet(play)
                players = tuple(replace(player, model=Network(player.model)) for player in players)
                ready.append((index, games[index].switch(start, players, seed, cutoff)))
            done = [(index, result) for index, result in ready if games[index].dead]
            pending = [(index, request) for index, request in ready if not games[index].dead]
            jobs, ready = [], []
            if done:
                for index, _ in done:
                    del games[index]
                conn.send(done)
                jobs = conn.recv()
            for network in range(len(networks)):
                group = [(index, vector) for index, (owner, vector) in pending if owner == network]
                if group:
                    evaluations = evaluate(networks[network], [vector for _, vector in group])
                    ready.extend((index, games[index].switch(evaluation))
                                 for (index, _), evaluation in zip(group, evaluations))
        # the run's networks die here, so long runs never pile them up
        del networks
        gc.collect()


@contextmanager
def pool(workers):
    context = get_context("spawn")
    cpus = sorted(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") else []
    pairs = [context.Pipe() for _ in range(workers)]
    # Daemon workers die with the caller, so a crash needs no teardown
    processes = [context.Process(target=worker, daemon=True, args=(child, cpus[i % len(cpus)] if cpus else None))
                 for i, (_, child) in enumerate(pairs)]
    for process, (_, child) in zip(processes, pairs):
        process.start()
        # the worker owns its end, so its death reaches the caller as EOFError
        child.close()
    yield [parent for parent, _ in pairs]
    for parent, _ in pairs:
        parent.send(None)
    for process in processes:
        process.join()


# jobs are play's arguments with each player's model an index into networks; results come back in job order
def run(pool, networks, jobs):
    jobs = list(enumerate(jobs))
    first = GAMES * len(pool)
    queue = iter(jobs[first:])
    for k, conn in enumerate(pool):
        conn.send(networks)
        conn.send(jobs[k:first:len(pool)])
    results = {}
    while len(results) < len(jobs):
        for conn in wait(pool):
            done = conn.recv()
            results.update(done)
            conn.send(list(islice(queue, len(done))))
    return [results[index] for index in range(len(jobs))]
