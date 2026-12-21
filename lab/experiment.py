from dataclasses import replace
from pathlib import Path

import numpy as np

from ai.batch import pool
from ai.curriculum import CURRICULUM
from ai.play import Player
from ai.train import WORKERS, simturns, train
from lab.match import load as games, match, save
from lab.rating import rate

EXPERIMENTS = Path("data/experiments")
# set by lab/Protocol.md
SIMULATIONS = 400
PAIRS = 250
# Elo SD from 16 seeds of one recipe (checkpoints/seed-noise-20261126/rescale.py)
SEED_NOISE = 19
MATCHUP_NOISE = 13


# the recipe resized to a budget in simturns
def scaled(budget, sims):
    stages = [replace(stage, sims=sims) for stage in CURRICULUM]
    share = budget / simturns(stages)
    return [replace(stage, games=round(stage.games * share)) for stage in stages]


def evaluate(folder, network, panel):
    networks = {**panel, "network": network}
    with pool(WORKERS) as conns, open(Path(folder, "games.jsonl"), "w") as file:
        for opponent in panel:
            players = Player("network", SIMULATIONS), Player(opponent, SIMULATIONS)
            rows, replays = match(conns, networks, *players, PAIRS)
            save(file, "network", opponent, rows, replays)
            print(f"{opponent} | win rate {np.mean(rows):.3f}", flush=True)


def experiment(folder, seed, curriculum, panel):
    # a wrong name fails before training
    panel = {name: Path(f"ai/models/pt2/{name}.pt2").read_bytes() for name in panel}
    train(folder, seed, curriculum)
    evaluate(folder, Path(folder, "final.pt2").read_bytes(), panel)


# every seed's results by opponent
def load(name):
    runs = []
    for path in EXPERIMENTS.glob(f"{name}/*/games.jsonl"):
        runs.append({second: rows for (_, second), rows in games(path).items()})
    return runs


# Elo gain and its standard error, from each seed's results
def compare(experiments, controls):
    arms = {"experiment": experiments, "control": controls}
    panel = controls[0].keys()
    results = {}
    for arm, runs in arms.items():
        for opponent in panel:
            # pool games across seeds
            results[arm, opponent] = []
            for run in runs:
                results[arm, opponent] += run[opponent]
    gain, luck = rate(results, "control")[0]["experiment"]
    noise = sum((SEED_NOISE**2 + MATCHUP_NOISE**2 / len(panel)) / len(runs) for runs in arms.values())
    return gain, np.sqrt(luck**2 + noise)
