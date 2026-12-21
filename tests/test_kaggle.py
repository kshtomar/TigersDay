import asyncio
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from lab import kaggle


class QueueTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        (self.root / "demo").mkdir()
        (self.root / "demo/README.md").touch()
        self.runs = [f"demo/a main {seed} 5.6e6 50 v8".split() for seed in (1, 2)]
        self.enterContext(patch.multiple(kaggle, EXPERIMENTS=self.root, git=lambda *args: "patch", SLOTS=1))
        self.clock = 10000
        self.enterContext(patch("lab.kaggle.time.time", lambda: self.clock))
        self.enterContext(patch("asyncio.sleep", side_effect=self.advance))

    def advance(self, seconds):
        self.clock += seconds
        assert self.clock < 20000

    def test_limits(self):
        with self.assertRaisesRegex(AssertionError, "shorten by 1"):
            kaggle.prepare("a" * 47 + "/b", *self.runs[0][1:])
        history = list(range(kaggle.PUSHES_PER_HOUR))
        self.assertEqual(kaggle.delay(history[:-1], 100), 0)
        self.assertEqual(kaggle.delay(history, 100), 3500)
        self.assertEqual(kaggle.delay(history, 3600), 0)

    async def test_refill_during_download(self):
        started = asyncio.Event()
        pushes = []

        async def cli(action, *args):
            if action == "push":
                slug = json.loads(Path(args[1], "kernel-metadata.json").read_text())["id"]
                pushes.append((slug, self.clock))
                started.set()
                return f"successfully pushed https://www.kaggle.com/code/{slug}"
            seed = int(args[0][-1])
            if action == "status":
                if seed == 2 and not pushes:
                    return "404 Client Error"
                return "KernelWorkerStatus.RUNNING" if self.clock < (10000 if seed == 1 else pushes[0][1]) + 3600 else "KernelWorkerStatus.COMPLETE"
            if seed == 1:
                await asyncio.wait_for(started.wait(), 1)
            job, _, _ = kaggle.prepare(*self.runs[seed - 1])
            output = args[2]
            output.mkdir()
            (output / "run.json").write_text(json.dumps(dict(job=job)))
            (output / "final.pt2").touch()
            (output / f"{job['title']}.log").write_text('[{"time":1,"data":"trained"}]')
            return "downloaded"

        with patch.object(kaggle, "kaggle", cli):
            await kaggle.queue(self.runs, self.root, 2)
            await kaggle.queue(self.runs, self.root, 2)
        self.assertEqual(self.clock, 17200)
        self.assertEqual(pushes, [(f"{kaggle.OWNER}/demo-a-2", 13600)])
        self.assertEqual((self.root / "demo/a/1/run.log").read_text(), "1s trained")

    async def test_supervisor(self):
        async def fail(action, *args):
            if action == "status":
                return "KernelWorkerStatus.ERROR"
            args[2].mkdir()
            (args[2] / "final.pt2").touch()

        with patch.object(kaggle, "kaggle", fail), self.assertRaises(ExceptionGroup) as stop:
            await kaggle.queue(self.runs[:1], self.root, 1)
        self.assertIn("failed, see", str(stop.exception.exceptions[0]))
        self.assertTrue((self.root / "failed/demo-a-1/0/final.pt2").exists())
        with patch.object(kaggle, "status", return_value="RUNNING"), self.assertRaises(ExceptionGroup) as stop:
            await kaggle.queue(self.runs[:1], self.root, 1)
        self.assertIn("exceeded", str(stop.exception.exceptions[0]))
        self.assertEqual(self.clock, 13600)
