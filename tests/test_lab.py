import json
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

import numpy as np

from ai.batch import pool
from ai.curriculum import FULL
from ai.play import Player
from ai.train import buffer_size
from lab.experiment import MATCHUP_NOISE, SEED_NOISE, compare, experiment, scaled
from lab.match import match
from lab.rating import ELO, rate


class MatchTests(unittest.TestCase):
    def test_swapped_match_complements(self):
        names = ("v21beta", "v22beta")
        networks = {name: Path(f"ai/models/pt2/{name}.pt2").read_bytes() for name in names}
        first, second = (Player(name, 10) for name in names)
        with pool(2) as workers:
            rows = match(workers, networks, first, second, 8)
            swapped = match(workers, networks, second, first, 8)
        # faction alone must not decide every game
        self.assertNotEqual(rows, swapped)
        for row, other in zip(rows, swapped, strict=True):
            # same two games, sides swapped
            self.assertEqual(row, [not won for won in reversed(other)])


class RatingTests(unittest.TestCase):
    def test_errors_cover_truth(self):
        rng = np.random.default_rng(0)
        truth, mysore = {"new": 40, "control": 0, "opponent": -60}, -74
        misses = []
        for _ in range(300):
            results = {}
            for first in ("new", "control"):
                gap = truth[first] - truth["opponent"]
                chances = 1 / (1 + np.exp(-np.array([gap - mysore, gap + mysore]) / ELO))
                # both games share their seed's luck
                results[first, "opponent"] = (rng.random((250, 1)) < chances).tolist()
            ratings, advantage = rate(results, "control")
            misses.append([(ratings["new"][0] - truth["new"]) / ratings["new"][1], (advantage[0] - mysore) / advantage[1]])
        np.testing.assert_allclose(np.mean(misses, axis=0), 0, atol=0.25)
        np.testing.assert_allclose(np.std(misses, axis=0), 1, atol=0.15)


class ExperimentTests(unittest.TestCase):
    # SIMS_SWEEP_RESULTS.md
    def test_scaled_gives_swept_buffers(self):
        buffers = {sims: buffer_size(scaled(5.6e6, sims)) for sims in (25, 50, 100, 200)}
        self.assertEqual(buffers, {25: 200_000, 50: 100_000, 100: 50_000, 200: 25_000})

    @patch.multiple("ai.train", BATCH=8, WARMUP=8, PHASE=16)
    @patch.multiple("lab.experiment", PAIRS=2, SIMULATIONS=10)
    def test_experiment_plays_panel(self):
        with tempfile.TemporaryDirectory() as folder:
            experiment(folder, 3, [replace(FULL, games=18, sims=10)], ["v8", "v11"])
            results = json.loads(Path(folder, "results.json").read_text())
        self.assertEqual({name: np.shape(rows) for name, rows in results.items()}, {"v8": (2, 2), "v11": (2, 2)})

    def test_errors_cover_seeds_and_matchups(self):
        rng = np.random.default_rng(0)
        panel = {"weak": -60, "strong": 50}

        def seed(elo):
            elo += rng.normal(0, SEED_NOISE)
            gaps = {name: elo - rating + rng.normal(0, MATCHUP_NOISE) for name, rating in panel.items()}
            chances = {name: 1 / (1 + np.exp(-np.array([gap + 74, gap - 74]) / ELO)) for name, gap in gaps.items()}
            return {name: (rng.random((250, 2)) < chance).tolist() for name, chance in chances.items()}

        misses = []
        for _ in range(300):
            gain, error = compare([seed(40) for _ in range(4)], [seed(0) for _ in range(4)])
            misses.append((gain - 40) / error)
        self.assertAlmostEqual(np.mean(misses), 0, delta=0.25)
        self.assertAlmostEqual(np.std(misses), 1, delta=0.15)


if __name__ == "__main__":
    unittest.main()
