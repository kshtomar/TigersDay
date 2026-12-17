import os
import random
import time
from collections import deque
from dataclasses import dataclass
from math import ceil
from typing import Callable

import numpy as np
import torch
import torch.nn.functional as F

import game.updater as Updater
import game.engine as Engine
from game.constants import *
from ai.batch import pool, run
from ai.neural import AlphaTiger, adamw, save_checkpoint
from ai.play import Player
from game.state import GameState

LR = 1e-3
BATCH = 256
# For each new position collected, how many replay samples to train on
TRAIN_RATIO = 8
# Avoid overfitting early batches
WARMUP = 1000
# positions collected between training bursts
PHASE = 4096
# Fraction of moves using full MCTS searches
PCR = 0.25
NOISE = 0.25
# blend final outcome with root value to lower variance
OUTCOME_WEIGHT = 0.75
# one self-play worker per core
WORKERS = os.cpu_count()


@dataclass
class Stage:
    start: Callable[[], GameState]
    # Set temperature to 0 after this many moves
    temperature_cutoff: int
    games: int


@dataclass
class Sample:
    vector: np.ndarray
    legal: np.ndarray
    policy: np.ndarray
    # value target from the British side, as the game result and root value are
    target: float


def stage_full_game() -> GameState:
    """Default setup position."""
    state = GameState()
    state.default_setup()
    return state

def stage_early_game() -> GameState:
    """Handmade position after the opening of the game."""
    state = GameState()
    state.default_setup()
    state.set_node_empty(random.randrange(NODES))
    state = perturb_state(state, 3)
    return state

def stage_mid_game() -> GameState:
    """Handmade position midway through the game."""
    state = GameState()
    for _ in range(random.randrange(5,7)):
        state.set_node_fresh_army(random.randrange(NODES))
    state.set_node_fort(NODE_TO_IDX["Seringapatam"])
    state.set_node_fort(NODE_TO_IDX["Coimbatore"])
    state.set_node_fort(NODE_TO_IDX["Erode"])
    state.set_node_fort(NODE_TO_IDX["Mahé"])
    for _ in range(random.randrange(2,5)):
        state.set_node_fort(random.randrange(NODES))
    state.set_node_fresh_army(random.randrange(NODES))
    state.turn = 2
    state = perturb_state(state, 3)
    return state

def stage_late_game() -> GameState:
    """Handmade position late in the game."""
    state = GameState()
    for _ in range(random.randrange(4,7)):
        state.set_node_fresh_army(random.randrange(NODES))
    state.set_node_fort(NODE_TO_IDX["Seringapatam"])
    state.set_node_fort(NODE_TO_IDX["Coimbatore"])
    for _ in range(random.randrange(2,5)):
        state.set_node_fort(random.randrange(NODES))
    state.set_node_fresh_army(random.randrange(NODES))
    state.turn = 3
    state = perturb_state(state, 3)
    return state

def stage_end_game() -> GameState:
    """Handmade position before the ending of the game."""
    state = GameState()
    for _ in range(random.randrange(6)):
        state.set_node_fort(random.randrange(NODES))
    for _ in range(random.randrange(6,8)):
        state.set_node_fresh_army(random.randrange(NODES))
    state.turn = 4
    state = perturb_state(state, 3)
    return state

def perturb_state(state, depth):
    for _ in range(depth):
        if Updater.get_state_winner(state) != 0:
            break

        legal_mask = Engine.get_legal_moves(state)
        state = Updater.get_next_state(state, np.random.choice(np.nonzero(legal_mask)[0]))
        while state.is_luck:
            outcomes = Updater.get_luck_outcomes(state)
            state = random.choice(outcomes)
    return state


END = Stage(stage_end_game, 3, 80_000)
LATE = Stage(stage_late_game, 6, 80_000)
MID = Stage(stage_mid_game, 9, 80_000)
EARLY = Stage(stage_early_game, 12, 80_000)
FULL = Stage(stage_full_game, 12, 80_000)
CURRICULUM = [END, LATE, MID, EARLY, FULL]


# About 12% of positions, the best share at TRAIN_RATIO 8 and LR 1e-3 (SIMS_SWEEP_RESULTS.md)
def buffer_size(curriculum):
    return sum(stage.games for stage in curriculum)


@dataclass
class Progress:
    curriculum: list
    sims: int
    seed: int
    buffer: deque
    # games in the next phase, sized from the last phase's positions per game
    phase_games: int
    games: int = 0
    stage: int = 0
    stage_games: int = 0
    credit: int = 0


def collect(conns, model, progress, stage, games):
    player = Player("learner", progress.sims, full=PCR, noise=NOISE)
    # runs never share a game seed while each plays fewer than 2**32 games
    first = progress.seed * 2**32 + progress.games
    jobs = [(stage.start(), (player,), seed, stage.temperature_cutoff) for seed in range(first, first + games)]
    samples = []
    for winner, _, positions in run(conns, {"learner": model}, jobs):
        for position in positions:
            # Train only on full searches
            if position.full:
                target = OUTCOME_WEIGHT * winner + (1 - OUTCOME_WEIGHT) * position.value
                samples.append(Sample(position.vector, position.legal, position.policy, target))
    return samples


def train_step(model, optimizer, batch):
    vectors = torch.tensor(np.array([sample.vector for sample in batch]), dtype=torch.float32)
    legal = torch.tensor(np.array([sample.legal for sample in batch]))
    policies = torch.tensor(np.array([sample.policy for sample in batch]))
    targets = torch.tensor([[sample.target] for sample in batch], dtype=torch.float32)
    value_logits, policy_logits = model(vectors, value_logits=True)
    value_loss = F.binary_cross_entropy_with_logits(value_logits, (targets + 1) / 2)
    policy_loss = F.cross_entropy(policy_logits.masked_fill(~legal, -1e9), policies)
    optimizer.zero_grad()
    (value_loss + policy_loss).backward()
    optimizer.step()
    return value_loss.item(), policy_loss.item()


def phase(conns, model, optimizer, progress):
    stage = progress.curriculum[progress.stage]
    games = min(progress.phase_games, stage.games - progress.stage_games)
    started = time.perf_counter()
    samples = collect(conns, model, progress, stage, games)
    rate = len(samples) / (time.perf_counter() - started)
    print(f"{stage.start.__name__} | games {games} | positions {len(samples)} | positions/s {rate:.0f}", flush=True)
    progress.buffer.extend(samples)
    progress.games += games
    progress.phase_games = ceil(PHASE * games / len(samples))
    # Positions collected before the buffer is ready earn no credit or stage games, so warmup never ends in a burst
    if len(progress.buffer) >= WARMUP:
        progress.stage_games += games
        progress.credit += TRAIN_RATIO * len(samples)
        if progress.stage == len(progress.curriculum) - 1:
            # LR falls linearly to zero over the last stage, set at the phase's midpoint
            midpoint = progress.stage_games - games / 2
            for group in optimizer.param_groups:
                group["lr"] = LR * (1 - midpoint / stage.games)
        steps = progress.credit // BATCH
        progress.credit -= steps * BATCH
        started = time.perf_counter()
        replay = list(progress.buffer)
        losses = [train_step(model, optimizer, random.sample(replay, BATCH)) for _ in range(steps)]
        elapsed = time.perf_counter() - started
        if losses:
            print(f"  steps {steps} in {elapsed:.1f}s | value/policy loss {np.mean(losses, axis=0)}", flush=True)
    if progress.stage_games == stage.games:
        progress.stage += 1
        progress.stage_games = 0


def loop(folder, model, optimizer, progress, workers, deadline):
    # checked after each phase, so every call makes progress even past its deadline
    overtime = False
    with pool(workers) as conns:
        while progress.stage < len(progress.curriculum) and not overtime:
            phase(conns, model, optimizer, progress)
            overtime = deadline is not None and time.time() > deadline
    if progress.stage < len(progress.curriculum):
        rngs = dict(random=random.getstate(), numpy=np.random.get_state())
        handoff = dict(model=model.state_dict(), optimizer=optimizer.state_dict(), progress=progress, rngs=rngs)
        torch.save(handoff, os.path.join(folder, "handoff.pt"))
    else:
        save_checkpoint(model, optimizer, progress.games, os.path.join(folder, "final.pt"))


# past the deadline, in time.time() seconds, the run stops after its phase and hands off to folder/handoff.pt
def train(folder, seed, curriculum=CURRICULUM, sims=100, workers=WORKERS, deadline=None):
    assert buffer_size(curriculum) >= max(WARMUP, BATCH)
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    model = AlphaTiger()
    # a run averages about 8 trained positions per game
    progress = Progress(curriculum, sims, seed, deque(maxlen=buffer_size(curriculum)), PHASE // 8)
    loop(folder, model, adamw(model, LR), progress, workers, deadline)


def continue_from(handoff, workers=WORKERS, deadline=None):
    saved = torch.load(handoff, weights_only=False)
    os.remove(handoff)
    model = AlphaTiger()
    model.load_state_dict(saved["model"])
    optimizer = adamw(model, LR)
    optimizer.load_state_dict(saved["optimizer"])
    random.setstate(saved["rngs"]["random"])
    np.random.set_state(saved["rngs"]["numpy"])
    loop(os.path.dirname(handoff), model, optimizer, saved["progress"], workers, deadline)
