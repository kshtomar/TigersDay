import gc
import io
import os
from contextlib import contextmanager
from itertools import islice
from multiprocessing import get_context
from multiprocessing.connection import wait

import torch

from ai.native._search import judge, leaves
from ai.play import Game
from game.constants import GAME_VECTOR_LENGTH

# games each worker runs simultaneously
GAMES = 32


def playable(name, pt2):
    program = torch.export.load(io.BytesIO(pt2)).module()
    reads_size = any(isinstance(node.meta.get("val"), torch.SymInt) for node in program.graph.nodes)
    # tracing would hardcode the batch size
    if reads_size:
        print(f"{name} reads its batch size, so it plays untraced, about 2x slower", flush=True)
        return program
    # deprecated but fast
    trace = torch.jit.trace(program, torch.zeros(2, GAME_VECTOR_LENGTH), check_trace=False)
    return torch.jit.optimize_for_inference(trace)


@torch.inference_mode()
def evaluate(network, vectors):
    values, logits = network(torch.from_numpy(vectors))
    # whole-batch conversions, not per row, which cost more than a tenth of the forward pass
    return values.numpy(), logits.numpy()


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
        networks = {name: playable(name, pt2) for name, pt2 in networks.items()}
        jobs = conn.recv()
        games = {}
        while jobs or games:
            games |= {index: Game(*job) for index, job in jobs}
            for game in games.values():
                game.advance()
            jobs = []
            done = {index: game.result for index, game in games.items() if game.winner}
            if done:
                games = {index: game for index, game in games.items() if not game.winner}
                conn.send(done)
                jobs = conn.recv()
            for name, network in networks.items():
                trees = [game.tree for game in games.values() if game.model == name]
                if trees:
                    judge(trees, *evaluate(network, leaves(trees)))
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


# networks are .pt2 bytes by name, jobs are arguments to play
def run(pool, networks, jobs):
    queue = enumerate(jobs)
    for conn in pool:
        conn.send(networks)
        conn.send(list(islice(queue, GAMES)))
    results = {}
    while len(results) < len(jobs):
        for conn in wait(pool):
            done = conn.recv()
            results.update(done)
            conn.send(list(islice(queue, len(done))))
    return [results[index] for index in range(len(jobs))]
