import gc
import io
import os
from contextlib import contextmanager
from dataclasses import dataclass, replace
from itertools import islice
from multiprocessing import get_context
from multiprocessing.connection import wait

import numpy as np
import torch
from greenlet import getcurrent, greenlet

from ai.neural import export
from ai.play import play
from game.constants import GAME_VECTOR_LENGTH

# games each worker keeps in flight; more fill bigger batches
GAMES = 8


@dataclass
class Network:
    # stands in for a shipped network: predict pauses the game until its worker evaluates the batch
    name: str

    def predict(self, state):
        return getcurrent().parent.switch((self.name, state.vector))


# an exported program loses its graph metadata when pickled, so it ships as its saved bytes
def shippable(network):
    if isinstance(network, torch.export.ExportedProgram):
        saved = io.BytesIO()
        torch.export.save(network, saved)
        return saved.getvalue()
    return network


# torch.jit is deprecated, but its frozen trace evaluates self-play batches about twice as fast as eager
def traced(network):
    trace = torch.jit.trace(network, torch.zeros(2, GAME_VECTOR_LENGTH), check_trace=False)
    return torch.jit.optimize_for_inference(trace)


def reads_sizes(program):
    return any(isinstance(node.meta.get("val"), torch.SymInt) for node in program.graph.nodes)


# exporting the learner each run also fails its first phase, not its last, if it cannot be saved
def playable(name, shipped):
    if isinstance(shipped, bytes):
        program = torch.export.load(io.BytesIO(shipped)).module()
    else:
        program = export(shipped).module()
    # the tracer silently bakes in the example's size wherever a program reads one
    if reads_sizes(program):
        print(f"{name} reads its batch size, so it plays untraced, about 2x slower", flush=True)
        return program
    return traced(program)


@torch.inference_mode()
def evaluate(network, vectors):
    values, logits = network(torch.from_numpy(np.asarray(vectors, dtype=np.float32)))
    # whole-batch conversions, not per row, which cost more than a tenth of the forward pass
    return values[:, 0].tolist(), logits.numpy()


def worker(conn, number):
    if hasattr(os, "sched_setaffinity"):
        cpus = sorted(os.sched_getaffinity(0))
        os.sched_setaffinity(0, {cpus[number % len(cpus)]})
    torch.set_num_threads(1)
    # Trained weights decay into subnormals, which are ~10x slower on x86
    torch.set_flush_denormal(True)
    # Trees use weak parent links; scan for cycles once per run, not per leaf.
    gc.disable()
    while (networks := conn.recv()) is not None:
        networks = {name: playable(name, network) for name, network in networks.items()}
        jobs = conn.recv()
        # what each game handed back when it last paused: a request, or play's result once it ends
        games, handed = {}, {}
        while jobs or games:
            for index, (start, players, seed, cutoff) in jobs:
                players = tuple(replace(player, model=Network(player.model)) for player in players)
                games[index] = greenlet(play)
                handed[index] = games[index].switch(start, players, seed, cutoff)
            done = {index: result for index, result in handed.items() if games[index].dead}
            requests = {index: request for index, request in handed.items() if not games[index].dead}
            jobs, handed = [], {}
            if done:
                for index in done:
                    del games[index]
                conn.send(done)
                jobs = conn.recv()
            for name, network in networks.items():
                batch = {index: vector for index, (owner, vector) in requests.items() if owner == name}
                if batch:
                    values, logits = evaluate(network, list(batch.values()))
                    for index, value, raw_logits in zip(batch, values, logits):
                        handed[index] = games[index].switch((value, raw_logits))
        # the run's networks die here, so long runs never pile them up
        del networks
        gc.collect()


@contextmanager
def pool(workers):
    context = get_context("spawn")
    conns, processes = [], []
    for number in range(workers):
        conn, child = context.Pipe()
        # Daemon workers die with the caller, so a crash needs no teardown
        process = context.Process(target=worker, daemon=True, args=(child, number))
        process.start()
        # the worker owns its end, so its death reaches the caller as EOFError
        child.close()
        conns.append(conn)
        processes.append(process)
    yield conns
    for conn in conns:
        conn.send(None)
    for process in processes:
        process.join()


# networks are eager or exported programs; jobs are play's arguments, with each player's model a name in networks
def run(pool, networks, jobs):
    queue = enumerate(jobs)
    shipped = {name: shippable(network) for name, network in networks.items()}
    for conn in pool:
        conn.send(shipped)
        conn.send(list(islice(queue, GAMES)))
    results = {}
    while len(results) < len(jobs):
        for conn in wait(pool):
            done = conn.recv()
            results.update(done)
            conn.send(list(islice(queue, len(done))))
    return [results[index] for index in range(len(jobs))]
