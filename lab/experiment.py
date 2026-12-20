import json
from dataclasses import replace
from pathlib import Path

import numpy as np

from ai.batch import pool
from ai.curriculum import CURRICULUM
from ai.play import Player
from ai.train import WORKERS, train
from lab.match import match
from lab.rating import rate

# set by lab/Protocol.md
SMALL = [replace(stage, games=20_000, sims=50) for stage in CURRICULUM]
SIMULATIONS = 400
PAIRS = 250
# releases near each scale's strength
SCALES = {"small": (SMALL, ["v16", "v17", "v18", "v19beta"]), "full": (CURRICULUM, ["v20", "v21", "v21beta", "v22beta"])}
# Elo SD from 16 seeds of one recipe (checkpoints/seed-noise-20261126/rescale.py)
SEED_NOISE = 19
MATCHUP_NOISE = 13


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


def experiment(folder, seed, scale):
    curriculum, panel = SCALES[scale]
    train(folder, seed, curriculum)
    evaluate(folder, Path(folder, "final.pt2").read_bytes(), panel)


# Elo gain and its standard error, from each seed's results
def compare(experiments, controls):
    arms = {"experiment": experiments, "control": controls}
    panel = controls[0].keys()
    results = {(arm, name): sum((seed[name] for seed in seeds), []) for arm, seeds in arms.items() for name in panel}
    gain, luck = rate(results, "control")[0]["experiment"]
    noise = sum((SEED_NOISE**2 + MATCHUP_NOISE**2 / len(panel)) / len(seeds) for seeds in arms.values())
    return gain, np.sqrt(luck**2 + noise)
