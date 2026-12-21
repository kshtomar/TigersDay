# python -m lab.kaggle < runs.txt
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
FILES = ("run.json", "run.log", "final.pt2")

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
    if not change.exists():
        home.mkdir(exist_ok=True)
        change.write_text(patch)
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

async def submit(job, patch, ticket):
    slug = f"{OWNER}/{ticket.name}"
    metadata = dict(id=slug, title=ticket.name, code_file="kernel.py", language="python", kernel_type="script", is_private=True, enable_internet=True)
    ledger = ticket.parent / "pushes"
    history, until = json.loads(ledger.read_text()) if ledger.exists() else ([], 0)
    with tempfile.TemporaryDirectory() as folder:
        Path(folder, "kernel-metadata.json").write_text(json.dumps(metadata))
        Path(folder, "kernel.py").write_text(f"{job = !r}\n{patch = !r}\n" + Path("lab/kernel.py").read_text())
        while True:
            wait = max(delay(history, time.time()), until - time.time())
            print(f"{slug} submitting in {wait:.0f}s", flush=True)
            if wait:
                await asyncio.sleep(wait)
            history = [*history, time.time()][-PUSHES_PER_HOUR:]
            ledger.write_text(json.dumps([history, 0]))
            # Record before pushing so an interrupted submission is never repeated.
            ticket.write_text(json.dumps(job))
            reply = await kaggle("push", "-p", folder)
            print(reply, flush=True)
            if "successfully pushed" in reply:
                assert reply.rstrip().rstrip("/").endswith("/" + slug), (slug, reply)
                return
            limited = "429 Client Error" in reply or "Too Many Requests" in reply
            assert limited or "session count" in reply, (slug, reply, ticket)
            until = time.time() + (1800 if limited else 180)
            ledger.write_text(json.dumps([history, until]))
            ticket.unlink()

async def monitor(ticket):
    while True:
        reply = await kaggle("status", f"{OWNER}/{ticket.name}")
        match = re.search(r"KernelWorkerStatus\.(\w+)", reply)
        status = match[1] if match else None
        if status == "COMPLETE":
            return
        if status in ("ERROR", "CANCEL_ACKNOWLEDGED"):
            ticket.unlink()
        missing = "404 Client Error" in reply or "kernels.get' was denied" in reply
        pending = not status and missing and time.time() - ticket.stat().st_mtime < 300
        assert pending or status in ("RUNNING", "QUEUED"), (ticket, reply)
        await asyncio.sleep(30)

async def download(job, home):
    slug = f"{OWNER}/{job['title']}"
    with tempfile.TemporaryDirectory(dir=home.parent) as folder:
        output = Path(folder, "output")
        reply = await kaggle("output", slug, "-p", str(output), "--file-pattern", "|".join(map(re.escape, FILES)))
        assert all((output / name).is_file() for name in FILES), (slug, reply)
        assert json.loads((output / "run.json").read_text())["job"] == job, slug
        for extra in output.glob("*.log"):
            if extra.name not in FILES:
                extra.unlink()
        output.rename(home)
    print(f"finished {home}", flush=True)

async def queue(runs, state):
    slots = asyncio.Semaphore(SLOTS)
    pushes = asyncio.Lock()

    async def run(ticket, job, home, patch):
        async with slots:
            if not ticket.exists():
                async with pushes:
                    await submit(job, patch, ticket)
                await asyncio.sleep(30)
            await monitor(ticket)
        await download(job, home)
        ticket.unlink()

    pending = {}
    assert runs, "expected runs on stdin"
    for args in runs:
        job, home, patch = prepare(*args)
        ticket = state / job["title"]
        if home.exists():
            assert json.loads((home / "run.json").read_text())["job"] == job, home
            continue
        if ticket.exists():
            assert json.loads(ticket.read_text()) == job, ticket
        assert ticket not in pending, ticket
        pending[ticket] = job, home, patch
    # Reattach to existing kernels before filling vacancies.
    async with asyncio.TaskGroup() as group:
        for ticket in sorted(pending, key=lambda path: not path.exists()):
            group.create_task(run(ticket, *pending[ticket]))

if __name__ == "__main__":
    if not __debug__:
        sys.exit("Run without -O for preflight checks")
    state = Path(git("rev-parse", "--git-common-dir"), "kaggle")
    state.mkdir(exist_ok=True)
    with (state / "lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        asyncio.run(queue([line.split() for line in sys.stdin if line.strip()], state))
