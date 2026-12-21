import asyncio
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from lab import kaggle


class QueueTests(unittest.IsolatedAsyncioTestCase):
    def test_limits(self):
        args = "main 123 5.6e6 50 v8".split()
        with self.assertRaisesRegex(AssertionError, "shorten by 1"):
            kaggle.prepare("a" * 45 + "/b", *args)
        history = list(range(kaggle.PUSHES_PER_HOUR))
        self.assertEqual(kaggle.delay(history[:-1], 100), 0)
        self.assertEqual(kaggle.delay(history, 100), 3500)
        self.assertEqual(kaggle.delay(history, 3600), 0)

    async def test_resume_and_refill_before_download(self):
        with tempfile.TemporaryDirectory() as folder:
            state = Path(folder)
            (state / "demo").mkdir()
            (state / "demo/README.md").touch()
            runs = [f"demo/a main {seed} 5.6e6 50 v8".split() for seed in (2, 1)]
            started = asyncio.Event()

            async def submit(job, change, ticket):
                self.assertEqual(job["seed"], 2)
                ticket.touch()
                started.set()

            async def download(job, home):
                if job["seed"] == 1:
                    self.assertFalse(started.is_set())
                    await asyncio.wait_for(started.wait(), 1)
                home.mkdir()
                (home / "run.json").write_text(json.dumps(dict(job=job)))

            with patch.multiple(kaggle, SLOTS=1, EXPERIMENTS=state, git=lambda *args: "", submit=submit, download=download):
                first, _, _ = kaggle.prepare(*runs[1])
                ticket = state / first["title"]
                ticket.write_text(json.dumps(first))
                with patch.object(kaggle, "kaggle", return_value="KernelWorkerStatus.ERROR"):
                    with self.assertRaisesRegex(AssertionError, "demo-a-1"):
                        await kaggle.monitor(ticket)
                self.assertFalse(ticket.exists())
                ticket.write_text(json.dumps(first))
                with patch.object(kaggle, "kaggle", return_value="KernelWorkerStatus.COMPLETE"), patch("asyncio.sleep"):
                    await kaggle.queue(runs, state)
                    self.assertTrue(started.is_set())
                    started.clear()
                    await kaggle.queue(runs, state)
                    self.assertFalse(started.is_set())
