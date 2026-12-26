import json
from dataclasses import replace
from pathlib import Path

import numpy as np

from ai.batch import pool
from ai.curriculum import CURRICULUM
from ai.play import Player
from ai.train import WORKERS, simturns, train
from lab.constants import EXPERIMENTS
from lab.match import match
from lab.rating import rate

# set by lab/Protocol.md
SIMULATIONS = 400
PAIRS = 250
# Elo SD from 16 seeds of one recipe (checkpoints/seed-noise-20261126/rescale.py)
SEED_NOISE = 19
MATCHUP_NOISE = 13


# the recipe resized to a budget in simturns
def scaled(budget, sims):
    # blended starts last as long at any budget
    blended, full = (replace(stage, sims=sims) for stage in CURRICULUM)
    share = (budget - simturns([blended])) / simturns([full])
    return [blended, replace(full, games=round(full.games * share))]


def evaluate(folder, network, panel):
    networks = {name: Path(f"ai/models/pt2/{name}.pt2").read_bytes() for name in panel}
    networks["network"] = network
    results = {}
    with pool(WORKERS) as conns:
        for opponent in panel:
            players = Player("network", SIMULATIONS), Player(opponent, SIMULATIONS)
            results[opponent] = match(conns, networks, *players, PAIRS)
            print(f"{opponent} | win rate {np.mean(results[opponent]):.3f}", flush=True)
    Path(folder, "results.json").write_text(json.dumps(results))


def experiment(folder, seed, curriculum, panel):
    train(folder, seed, curriculum)
    evaluate(folder, Path(folder, "final.pt2").read_bytes(), panel)


# every seed's results
def load(name):
    return [json.loads(path.read_text())["results"] for path in EXPERIMENTS.glob(f"{name}/*/run.json")]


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
