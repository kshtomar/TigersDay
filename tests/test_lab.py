import json
import os
import shutil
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
from game.constants import BRITISH_WIN, MYSORE_WIN
from game.replay import states
from game.updater import get_state_winner
from lab.experiment import MATCHUP_NOISE, SEED_NOISE, compare, experiment, scaled
from lab.kaggle import prepare, queue
from lab.match import load, match
from lab.rating import ELO, rate
from lab.tournament import matchups, play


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


# hour long jobs, five at a time, over a bad connection
class FakeKaggle:
    def __init__(self, broken=(), unwanted=None):
        self.broken = broken
        # refused until every other job is in
        self.unwanted = unwanted
        self.clock = 0
        self.calls = 0
        self.jobs = {}
        self.pushes = []
        self.refused = set()
        self.refusals = []

    def sleep(self, seconds):
        self.clock += seconds
        assert self.clock < 15_000, "queue never ends"

    def __call__(self, action, *arguments):
        self.calls += 1
        unanswered = self.calls % 7 == 0 and self.unwanted not in arguments
        if unanswered and action != "push":
            return "urllib3.exceptions.NameResolutionError"
        if action == "push":
            names = {}
            exec(Path(arguments[1], "kernel.py").read_text().splitlines()[0], names)
            slug = names["JOB"]["slug"]
            self.refused.add(slug)
            if sum(self.clock < start + 3600 for _, start in self.jobs.values()) == 5:
                self.refusals.append(self.clock)
                return "Kernel push error: Maximum batch CPU session count of 5 reached."
            if slug == self.unwanted and len(self.pushes) < 11:
                return "Kernel push error: unwanted"
            self.pushes.append(slug)
            self.jobs[slug] = names["JOB"], self.clock
            # it can hang after the job went through
            if unanswered:
                return ""
            return f"Kernel version 1 successfully pushed. https://www.kaggle.com/code/{slug}"
        if arguments[0] not in self.jobs:
            return "404 Client Error" if arguments[0] in self.refused else "Permission 'kernels.get' was denied"
        job, start = self.jobs[arguments[0]]
        if action == "status":
            # new jobs look missing at first
            if self.clock < start + 150:
                return "Permission 'kernels.get' was denied"
            state = "RUNNING" if self.clock < start + 3600 else "ERROR" if job["slug"] in self.broken else "COMPLETE"
            return f'has status "KernelWorkerStatus.{state}"'
        for name in arguments[4].split("|"):
            Path(arguments[2], name).write_text(json.dumps(job))
        log = [dict(stream_name="stdout", time=1.2, data="trained\n"), dict(stream_name="stdout", time=60.7, data="played\n")]
        Path(arguments[2], job["slug"].split("/")[1] + ".log").write_text(json.dumps(log))
        return "Kernel log downloaded to"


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
        # one README covers both arms
        self.homes = {f"data/experiments/idea/{arm}/{seed}" for arm in ("small", "full") for seed in range(6)}
        self.runs = [[f"idea/{arm}", "branch", str(seed), "CURRICULUM", "v8"] for arm in ("small", "full") for seed in range(6)]

    def git(self, *arguments):
        subprocess.run(["git", "-c", "user.name=test", "-c", "user.email=test", *arguments], check=True)

    def commit(self, code):
        Path("code.py").write_text(code)
        self.git("add", ".")
        self.git("commit", "-q", "-m", "code")

    def play(self, fake, runs, hours=100):
        with patch("lab.kaggle.kaggle", fake), patch("time.sleep", fake.sleep), patch("time.time", lambda: fake.clock):
            queue([prepare(*run) for run in runs], hours)

    def saved(self):
        return {str(path.parent) for path in Path("data/experiments").glob("*/*/*/run.json")}

    def test_one_failure_spares_the_rest(self):
        fake = FakeKaggle(broken=["krishs1234/tigersday-idea-small-3"], unwanted="krishs1234/tigersday-idea-small-1")
        # someone else's job holds a slot
        fake.jobs["other"] = {}, 0
        with self.assertRaisesRegex(AssertionError, "idea-small-3"):
            self.play(fake, self.runs)
        self.assertEqual(self.saved(), self.homes - {"data/experiments/idea/small/3"})
        self.assertEqual({path.name for path in Path("data/experiments/idea/small/0").iterdir()}, {"run.json", "run.log", "games.jsonl", "final.pt2"})
        self.assertEqual(Path("data/experiments/idea/small/0/run.log").read_text(), "1s trained\n61s played\n")
        self.assertGreaterEqual(min(np.diff(fake.refusals)), 300)
        self.assertNotIn("README", Path("data/experiments/idea/small/change.patch").read_text())
        # the patch turns main into the branch
        self.git("checkout", "-q", "main")
        self.git("apply", "data/experiments/idea/small/change.patch")
        self.assertEqual(Path("code.py").read_text(), "new\n")

    def test_restart_repeats_nothing(self):
        fake = FakeKaggle()
        with self.assertRaisesRegex(AssertionError, "unfinished .*idea-full-5"):
            self.play(fake, self.runs, hours=1.5)
        self.assertLess(fake.clock, 2 * 3600)
        self.assertTrue(0 < len(self.saved()) < 12)
        self.play(fake, self.runs)
        self.assertEqual(self.saved(), self.homes)
        self.assertEqual(len(fake.pushes), 12)

    def test_older_run_is_not_collected(self):
        fake = FakeKaggle()
        name, branch, seed, curriculum, opponent = self.runs[0]
        self.play(fake, [[name, branch, seed, curriculum, opponent]])
        shutil.rmtree(f"data/experiments/{name}/{seed}")
        with self.assertRaisesRegex(AssertionError, "older run"):
            self.play(fake, [[name, branch, seed, curriculum, "v9"]])
        self.assertEqual(self.saved(), set())

    def test_mistake_stops_before_launching(self):
        fake = FakeKaggle()
        with self.assertRaisesRegex(AssertionError, "typo has no README"):
            self.play(fake, self.runs + [["typo/small", *self.runs[0][1:]]])
        self.assertEqual(fake.pushes, [])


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
