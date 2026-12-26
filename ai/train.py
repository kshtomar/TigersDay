import os
import random
import time
from collections import deque
from dataclasses import dataclass, replace
from math import ceil

import numpy as np
import torch
import torch.nn.functional as F
from torch.optim.swa_utils import AveragedModel

from ai.batch import pool, run
from ai.curriculum import CURRICULUM, blended_start
from ai.neural import AlphaTiger, adamw, export, save_checkpoint
from ai.play import FAST, Player
from game.constants import BRITISH_WIN, MYSORE_WIN, TURNS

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
# surprises from inside the search trees, per new position and per replay sample
SURPRISES = 0.25
# moves at temperature 1 per game turn left
EXPLORE = 3
# the final network is the average over this last share of the run
AVERAGED = 0.1
# one self-play worker per core
WORKERS = os.cpu_count()


@dataclass
class Sample:
    vector: np.ndarray
    legal: np.ndarray
    policy: np.ndarray
    # value target from the British side, as the game result and root value are
    target: float


# grows slower than the run, reaching 400,000 after the 4.2 million positions of a full scale run
def buffer_size(positions):
    return round(max(100_000, 400_000 * (positions / 4.2e6) ** 0.7))


# self-play compute: game turns × expected simulations per turn × games, summed over stages
def simturns(curriculum):
    total = 0
    for stage in curriculum:
        sims = PCR * stage.sims + (1 - PCR) * (stage.sims // FAST)
        total += stage.turns * sims * stage.games
    return total


@dataclass
class Progress:
    curriculum: list
    seed: int
    buffer: deque
    surprises: deque
    average: AveragedModel
    # games in the next phase, sized from the last phase's positions per game
    phase_games: int
    games: int = 0
    positions: int = 0
    stage: int = 0
    stage_games: int = 0
    credit: int = 0

    def share(self):
        stage = self.curriculum[self.stage]
        played = [*self.curriculum[:self.stage], replace(stage, games=self.stage_games)]
        return simturns(played) / simturns(self.curriculum)


def collect(conns, model, progress, stage, games):
    player = Player("learner", stage.sims, full=PCR, noise=NOISE)
    # runs never share a game seed while each plays fewer than 2**32 games
    first = progress.seed * 2**32 + progress.games
    jobs = []
    for game in range(games):
        start = blended_start(stage.chance * (1 - (progress.stage_games + game) / stage.games))
        jobs.append((start, (player,), first + game, EXPLORE * (TURNS + 1 - start.turn)))
    samples, surprises, wins = [], [], {BRITISH_WIN: 0, MYSORE_WIN: 0}
    for winner, _, positions in run(conns, {"learner": export(model)}, jobs):
        wins[winner] += 1
        # Train only on full searches
        searched = [position for position in positions if position.full]
        for position in searched:
            target = OUTCOME_WEIGHT * winner + (1 - OUTCOME_WEIGHT) * position.value
            samples.append(Sample(position.vector, position.legal, position.policy, target))
        found = [position.surprise for position in searched if position.surprise]
        # rounds up or down at random, so short games give their share
        count = int(len(searched) * SURPRISES + random.random())
        surprises += sorted(found, key=lambda surprise: surprise.gap, reverse=True)[:count]
    return samples, surprises, wins


def train_step(model, optimizer, batch, surprises):
    vectors = torch.tensor(np.array([sample.vector for sample in batch + surprises]), dtype=torch.float32)
    legal = torch.tensor(np.array([sample.legal for sample in batch]))
    policies = torch.tensor(np.array([sample.policy for sample in batch]))
    targets = [sample.target for sample in batch] + [surprise.value for surprise in surprises]
    targets = torch.tensor(targets, dtype=torch.float32)[:, None]
    # export switches to eval mode
    model.train()
    value_logits, policy_logits = model(vectors, value_logits=True)
    # surprises add to the value loss at the weight of an ordinary sample, and have no policy
    value_loss = F.binary_cross_entropy_with_logits(value_logits, (targets + 1) / 2, reduction="sum") / len(batch)
    policy_loss = F.cross_entropy(policy_logits[:len(batch)].masked_fill(~legal, -1e9), policies)
    optimizer.zero_grad()
    (value_loss + policy_loss).backward()
    optimizer.step()
    return value_loss.item(), policy_loss.item()


def phase(conns, model, optimizer, progress):
    stage = progress.curriculum[progress.stage]
    games = min(progress.phase_games, stage.games - progress.stage_games)
    started = time.perf_counter()
    samples, surprises, wins = collect(conns, model, progress, stage, games)
    rate = len(samples) / (time.perf_counter() - started)
    progress.buffer.extend(samples)
    progress.surprises.extend(surprises)
    progress.games += games
    progress.positions += len(samples)
    while len(progress.buffer) > buffer_size(progress.positions):
        progress.buffer.popleft()
    while len(progress.surprises) > SURPRISES * len(progress.buffer):
        progress.surprises.popleft()
    progress.phase_games = ceil(PHASE * games / len(samples))
    # Positions collected before the buffer is ready earn no credit or stage games, so warmup never ends in a burst
    ready = len(progress.buffer) >= WARMUP
    if ready:
        progress.stage_games += games
        progress.credit += TRAIN_RATIO * len(samples)
    played = f"games {progress.stage_games}/{stage.games} | british {wins[BRITISH_WIN]} | mysore {wins[MYSORE_WIN]}"
    collected = f"positions {len(samples)} | positions/s {rate:.0f} | buffer {len(progress.buffer)}"
    print(f"stage {progress.stage + 1} of {len(progress.curriculum)} | {played} | {collected}", flush=True)
    if ready:
        steps = progress.credit // BATCH
        progress.credit -= steps * BATCH
        started = time.perf_counter()
        replay, surprises = list(progress.buffer), list(progress.surprises)
        averaging = progress.share() > 1 - AVERAGED
        losses = []
        for _ in range(steps):
            extra = random.sample(surprises, round(SURPRISES * BATCH))
            losses.append(train_step(model, optimizer, random.sample(replay, BATCH), extra))
            if averaging:
                progress.average.update_parameters(model)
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
        final = progress.average.module
        save_checkpoint(final, optimizer, progress.games, os.path.join(folder, "final.pt"))
        with open(os.path.join(folder, "final.pt2"), "wb") as file:
            file.write(export(final))


# past the deadline, in time.time() seconds, the run stops after its phase and hands off to folder/handoff.pt
def train(folder, seed, curriculum=CURRICULUM, workers=WORKERS, deadline=None):
    os.makedirs(folder, exist_ok=True)
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    model = AlphaTiger()
    # a run averages about 8 trained positions per game
    progress = Progress(curriculum, seed, deque(), deque(), AveragedModel(model), PHASE // 8)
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
