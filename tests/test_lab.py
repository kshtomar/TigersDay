import json
import os
import subprocess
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
from game.constants import BRITISH_WIN, MYSORE_WIN
from game.replay import states
from game.updater import get_state_winner
from lab.kaggle import FILES, launch
from lab.match import load, match
from lab.tournament import matchups, play
from lab.rating import ELO, rate


class MatchTests(unittest.TestCase):
    def test_swapped_match_complements(self):
        names = ("v21beta", "v22beta")
        networks = {name: Path(f"ai/models/pt2/{name}.pt2").read_bytes() for name in names}
        first, second = (Player(name, 10) for name in names)
        with pool(2) as workers:
            rows, replays = match(workers, networks, first, second, 8)
            swapped, _ = match(workers, networks, second, first, 8)
        # faction alone must not decide every game
        self.assertNotEqual(rows, swapped)
        for row, other in zip(rows, swapped, strict=True):
            # same two games, sides swapped
            self.assertEqual(row, [not won for won in reversed(other)])
        # saved moves replay to the same winners
        for (british, mysore), (first_british, first_mysore) in zip(rows, replays):
            self.assertEqual(get_state_winner(list(states(first_british))[-1]) == BRITISH_WIN, british)
            self.assertEqual(get_state_winner(list(states(first_mysore))[-1]) == MYSORE_WIN, mysore)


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

    def test_linear_errors_cover_truth(self):
        rng = np.random.default_rng(0)
        truth = dict(zip("abcdef", [0, -400, -250, -100, 100, 250]))
        mysore, slope = -40, -0.4
        misses = []
        for _ in range(100):
            results = {}
            for first, second in zip("abcdef", "bcdefa"):
                gap = truth[first] - truth[second]
                advantage = mysore + slope * (truth[first] + truth[second]) / 2
                chances = 1 / (1 + np.exp(-np.array([gap - advantage, gap + advantage]) / ELO))
                results[first, second] = (rng.random((200, 2)) < chances).tolist()
            ratings, fitted, steepness = rate(results, "a", linear=True)
            misses.append([(ratings["f"][0] - truth["f"]) / ratings["f"][1], (fitted[0] - mysore) / fitted[1], (steepness[0] - slope) / steepness[1]])
        np.testing.assert_allclose(np.mean(misses, axis=0), 0, atol=0.3)
        np.testing.assert_allclose(np.std(misses, axis=0), 1, atol=0.2)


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
            results = load(Path(folder, "games.jsonl"))
        self.assertEqual({name: np.shape(rows) for name, rows in results.items()}, {("network", "v8"): (2, 2), ("network", "v11"): (2, 2)})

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


class KaggleTests(unittest.TestCase):
    def setUp(self):
        self.addCleanup(os.chdir, os.getcwd())
        kernel = Path("lab/kernel.py").read_text()
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        os.chdir(folder.name)
        Path("lab").mkdir()
        Path("lab/kernel.py").write_text(kernel)
        self.git("init", "-q", "-b", "main")
        self.commit("old\n")
        self.git("update-ref", "refs/remotes/origin/main", "main")
        self.git("checkout", "-q", "-b", "branch")
        Path("data/experiments/idea").mkdir(parents=True)
        Path("data/experiments/idea/README.md").write_text("prediction")
        self.commit("new\n")
        self.pushed = []

    def git(self, *arguments):
        subprocess.run(["git", "-c", "user.name=test", "-c", "user.email=test", *arguments], check=True)

    def commit(self, code):
        Path("code.py").write_text(code)
        self.git("add", ".")
        self.git("commit", "-q", "-m", "code")

    def run_job(self, replies):
        replies = iter(replies)

        def kaggle(action, *arguments):
            expected, reply = next(replies)
            self.assertEqual(action, expected)
            if action == "push":
                source = Path(arguments[1], "kernel.py").read_text()
                self.pushed.append(source)
                job = {}
                exec(source.splitlines()[0], job)
                self.job = job["JOB"]
            if "log downloaded" in reply:
                for name in FILES:
                    Path(arguments[2], name).write_text(json.dumps(self.job))
            return reply

        with patch("lab.kaggle.kaggle", kaggle), patch("time.sleep"):
            launch("idea", "branch", "7", "CURRICULUM", ["v8"])
        self.assertIsNone(next(replies, None))

    accepted = "push", "Kernel version 1 successfully pushed. https://www.kaggle.com/code/krishs1234/tigersday-idea-7"
    missing = "status", "Permission 'kernels.get' was denied"
    running = "status", 'has status "KernelWorkerStatus.RUNNING"'
    complete = "status", 'has status "KernelWorkerStatus.COMPLETE"'
    downloaded = "output", "Kernel log downloaded to"

    def test_waits_out_kaggle(self):
        full = "push", "Kernel push error: Maximum batch CPU session count of 5 reached."
        offline = "status", "urllib3.exceptions.NameResolutionError"
        limited = "output", "429 Client Error"
        self.run_job([self.missing, full, self.missing, self.accepted, self.missing, self.running, offline, self.complete, limited, self.downloaded])
        self.assertEqual({path.name for path in Path("data/experiments/idea/7").iterdir()}, set(FILES))
        self.assertNotIn("README", Path("data/experiments/idea/change.patch").read_text())
        # the patch turns main into the branch
        self.git("checkout", "-q", "main")
        self.git("apply", "data/experiments/idea/change.patch")
        self.assertEqual(Path("code.py").read_text(), "new\n")

    def test_stops_on_failure(self):
        failed = "status", 'has status "KernelWorkerStatus.ERROR"'
        refused = "push", "400 Client Error: Bad Request"
        for replies in ([self.missing, refused], [self.missing, self.accepted, failed]):
            with self.assertRaises(AssertionError):
                self.run_job(replies)
        self.assertFalse(Path("data/experiments/idea/7").exists())

    def test_restart_picks_up_job(self):
        with self.assertRaises(StopIteration):
            self.run_job([self.missing, self.accepted])
        self.run_job([self.running, self.complete, self.downloaded])
        self.assertEqual(len(self.pushed), 1)


class TournamentTests(unittest.TestCase):
    @patch.multiple("lab.tournament", PAIRS=1, SIMULATIONS=5)
    def test_shards_play_every_matchup_once(self):
        names = ["v8", "v11", "v12", "v13", "v14"]
        played = []
        with tempfile.TemporaryDirectory() as folder:
            for shard in range(5):
                play(folder, names, shard)
                played += load(Path(folder, "games.jsonl"))
        self.assertEqual(sorted(played), sorted(matchups(names)))


if __name__ == "__main__":
    unittest.main()
