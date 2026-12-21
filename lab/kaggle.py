# python -m lab.kaggle 3 < runs.txt  # maximum hours per kernel
# idea/arm branch seed simturns simulations opponents...
# wide-value/small wide-value 520100 5.6e6 50 v16 v17 v18 v19beta
import asyncio
import fcntl
import json
import re
import subprocess
import sys
import tempfile
import time
from functools import cache
from pathlib import Path

EXPERIMENTS = Path("data/experiments")
OWNER = "krishs1234"
SLOTS = 5
PUSHES_PER_HOUR = 15
FAILED = ("ERROR", "CANCEL_ACKNOWLEDGED")

@cache
def git(*args):
    output = subprocess.check_output(["git", *args], text=True)
    return output if args[0] == "diff" else output.strip()

def prepare(name, branch, seed, budget, sims, *panel):
    idea, arm = name.split("/")
    seed, budget, sims = int(seed), float(budget), int(sims)
    title = f"{idea}-{arm}-{seed}"
    assert len(title) <= 50, f"{title} is {len(title)} characters, shorten by {len(title) - 50}"
    assert re.fullmatch("[a-z0-9]+(-[a-z0-9]+)*", title) and idea and arm, title
    assert 0 <= seed < 2**32 and 0 < budget < float("inf") and sims > 0, title
    assert panel and len(set(panel)) == len(panel), panel
    home = EXPERIMENTS / idea / arm
    assert (home.parent / "README.md").is_file(), home.parent / "README.md"
    commit = git("rev-parse", "--verify", "--end-of-options", branch + "^{commit}")
    base = git("merge-base", "origin/main", commit)
    for opponent in panel:
        git("cat-file", "-e", f"{commit}:ai/models/pt2/{opponent}.pt2")
    job = dict(title=title, base=base, commit=commit, seed=seed, budget=budget, sims=sims, panel=list(panel))
    change = home / "change.patch"
    patch = git("diff", "--binary", base, commit, "--", ".", ":!data")
    if any(home.glob("*/run.json")):
        assert change.read_text() == patch, change
    return job, home / str(seed), patch

async def kaggle(*args):
    command = [sys.executable, "-m", "kaggle", "kernels", *args]
    result = await asyncio.to_thread(subprocess.run, command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=180)
    assert args[0] != "output" or result.returncode == 0, (args, result.stdout)
    return result.stdout

def delay(history, now):
    if len(history) < PUSHES_PER_HOUR:
        return 0
    return max(0, history[-PUSHES_PER_HOUR] + 3600 - now)

async def status(slug):
    reply = await kaggle("status", slug)
    if "404 Client Error" in reply or "kernels.get' was denied" in reply:
        return "MISSING"
    match = re.search(r"KernelWorkerStatus\.(\w+)", reply)
    assert match, (slug, reply)
    return match[1]

async def submit(job, patch, ledger):
    slug = f"{OWNER}/{job['title']}"
    metadata = dict(id=slug, title=job["title"], code_file="kernel.py", language="python", kernel_type="script", is_private=True, enable_internet=True)
    history, until = json.loads(ledger.read_text()) if ledger.exists() else ([], 0)
    with tempfile.TemporaryDirectory() as folder:
        Path(folder, "kernel-metadata.json").write_text(json.dumps(metadata))
        Path(folder, "kernel.py").write_text(f"{job = !r}\n{patch = !r}\n" + Path("lab/kernel.py").read_text())
        while True:
            wait = max(delay([t for t, _ in history], time.time()), until - time.time())
            print(f"{slug} submitting in {wait:.0f}s", flush=True)
            if wait:
                await asyncio.sleep(wait)
            start = time.time()
            history = [*history, (start, slug)][-PUSHES_PER_HOUR:]
            ledger.write_text(json.dumps([history, 0]))
            reply = await kaggle("push", "-p", folder)
            print(reply, flush=True)
            if "successfully pushed" in reply:
                assert reply.rstrip().rstrip("/").endswith("/" + slug), (slug, reply)
                return start
            limited = "429 Client Error" in reply or "Too Many Requests" in reply
            assert limited or "session count" in reply, (slug, reply)
            until = time.time() + (1800 if limited else 180)
            history[-1] = (start, None)
            ledger.write_text(json.dumps([history, until]))

async def download(job, home, failed=False):
    slug = f"{OWNER}/{job['title']}"
    home.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=home.parent) as folder:
        output = Path(folder, "output")
        reply = await kaggle("output", slug, "-p", output, "--file-pattern", r"run\.json|final\.pt2")
        log = output / f"{job['title']}.log"
        if log.exists():
            lines = json.loads(log.read_text())
            (output / "run.log").write_text("".join(f"{line['time']:.0f}s {line['data']}" for line in lines))
            log.unlink()
        if not failed:
            assert (output / "final.pt2").is_file() and (output / "run.log").is_file(), (slug, reply)
            assert json.loads((output / "run.json").read_text())["job"] == job, slug
        output.rename(home)
    assert not failed, f"{slug} failed, see {home}"
    print(f"finished {home}", flush=True)

async def queue(runs, state, hours):
    assert runs and 0 < hours < float("inf"), "expected runs and positive hours"
    slots, pushes = asyncio.Semaphore(SLOTS), asyncio.Lock()
    ledger = state / "pushes.json"
    history = json.loads(ledger.read_text())[0] if ledger.exists() else []
    recent = {slug: t for t, slug in history}

    async def run(slug, job, home, patch):
        async with slots:
            current = await status(slug)
            start = recent.get(slug, 0)
            failures = state / "failed" / job["title"]
            # A new kernel can still look missing after a restart.
            missing = current == "MISSING" and time.time() - start >= 300
            retry = current in FAILED and (failures / str(start)).exists()
            if missing or retry:
                async with pushes:
                    start = await submit(job, patch, ledger)
                current = "QUEUED"
            observed = start or time.time()
            while current in ("QUEUED", "RUNNING", "MISSING"):
                elapsed = time.time() - observed
                assert current != "MISSING" or elapsed < 300, f"{slug} never appeared"
                assert elapsed < hours * 3600, f"{slug} exceeded {hours} hours"
                await asyncio.sleep(30)
                current = await status(slug)
            assert current in ("COMPLETE", *FAILED), (slug, current)
            if current in FAILED:
                await download(job, failures / str(start), True)
        await download(job, home)

    pending, changes = {}, {}
    for args in runs:
        job, home, patch = prepare(*args)
        slug = f"{OWNER}/{job['title']}"
        previous = changes.setdefault(home.parent, patch)
        assert previous == patch, home.parent
        if home.exists():
            assert json.loads((home / "run.json").read_text())["job"] == job, home
            continue
        assert slug not in pending, slug
        pending[slug] = job, home, patch
    for arm, patch in changes.items():
        arm.mkdir(exist_ok=True)
        (arm / "change.patch").write_text(patch)
    async with asyncio.TaskGroup() as group:
        for slug in sorted(pending, key=lambda slug: slug not in recent):
            group.create_task(run(slug, *pending[slug]))

if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 2:
        sys.exit("Usage: python -m lab.kaggle HOURS < runs.txt")
    state = Path(git("rev-parse", "--git-common-dir"), "kaggle")
    state.mkdir(exist_ok=True)
    with (state / "lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        asyncio.run(queue([line.split() for line in sys.stdin if line.strip()], state, float(sys.argv[1])))
