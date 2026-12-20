import unittest
from pathlib import Path

import numpy as np

from ai.batch import pool
from ai.play import Player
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


if __name__ == "__main__":
    unittest.main()
