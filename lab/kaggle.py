# python -m lab.kaggle < runs.txt
# idea/arm branch seed simturns simulations opponents...
# wide-value/small wide-value 520100 5.6e6 50 v16 v17 v18 v19beta
# Supervise the exit code. After fixing a failure rerun the same list.
# For an ambiguous push check Kaggle before clearing its ticket in the shared Git directory.
import asyncio
import fcntl
import json
import re
import shlex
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
    if change.exists():
        assert change.read_text() == patch, f"{home} already has different code"
    return job, home / str(seed), patch


async def kaggle(*args):
    command = [sys.executable, "-m", "kaggle", "kernels", *args]
    result = await asyncio.to_thread(subprocess.run, command, capture_output=True, text=True, timeout=180)
    reply = result.stderr + result.stdout
    if result.returncode and args[0] == "output":
        print(reply, file=sys.stderr, flush=True)
        result.check_returncode()
    return reply


# Count attempts across restarts and worktrees, including refused pushes.
def delay(history, now):
    if len(history) < PUSHES_PER_HOUR:
        return 0
    return max(0, history[-PUSHES_PER_HOUR] + 3600 - now)


async def submit(job, patch, ticket):
    title = job["title"]
    slug = f"{OWNER}/{title}"
    metadata = dict(id=slug, title=title, code_file="kernel.py", language="python", kernel_type="script", is_private=True, enable_internet=True)
    ledger = ticket.parent / "pushes"
    history = list(map(float, ledger.read_text().split())) if ledger.exists() else []
    cooldown = ticket.parent / "cooldown"
    with tempfile.TemporaryDirectory() as folder:
        Path(folder, "kernel-metadata.json").write_text(json.dumps(metadata))
        Path(folder, "kernel.py").write_text(f"{job = !r}\n{patch = !r}\n" + Path("lab/kernel.py").read_text())
        while True:
            until = float(cooldown.read_text()) if cooldown.exists() else 0
            wait = max(delay(history, time.time()), until - time.time())
            if wait:
                print(f"{title} waiting {wait:.0f}s for push budget", flush=True)
                await asyncio.sleep(wait)
            history.append(time.time())
            ledger.write_text(" ".join(map(str, history[-PUSHES_PER_HOUR:])))
            # An interrupted push may already be running.
            print(f"submitting {slug}", flush=True)
            ticket.write_text(json.dumps(job))
            reply = await kaggle("push", "-p", folder)
            limited = "429 Client Error" in reply or "Too Many Requests" in reply
            if "session count" in reply or limited:
                ticket.unlink()
                cooldown.write_text(str(time.time() + (1800 if limited else 180)))
                print(reply, file=sys.stderr, flush=True)
                continue
            assert "successfully pushed" in reply and reply.rstrip().rstrip("/").endswith("/" + slug), (slug, reply, ticket)
            print(reply, flush=True)
            return


async def monitor(ticket):
    slug = f"{OWNER}/{ticket.name}"
    while True:
        reply = await kaggle("status", slug)
        status = re.search(r"KernelWorkerStatus\.(\w+)", reply)
        if status:
            state = status[1]
            if state == "COMPLETE":
                return
            if state in ("ERROR", "CANCEL_ACKNOWLEDGED"):
                ticket.unlink()
            assert state in ("RUNNING", "QUEUED"), (slug, reply)
        else:
            missing = "404 Client Error" in reply or "kernels.get' was denied" in reply
            assert missing and time.time() - ticket.stat().st_mtime < 300, (slug, reply, ticket)
        await asyncio.sleep(30)


async def download(job, home):
    slug = f"{OWNER}/{job['title']}"
    with tempfile.TemporaryDirectory(dir=home.parent) as folder:
        reply = await kaggle("output", slug, "-p", folder, "--file-pattern", "|".join(map(re.escape, FILES)))
        for name in FILES:
            assert Path(folder, name).is_file(), (slug, name, reply)
        assert json.loads(Path(folder, "run.json").read_text())["job"] == job, slug
        ready = Path(folder, "ready")
        ready.mkdir()
        for name in FILES:
            Path(folder, name).rename(ready / name)
        ready.rename(home)
    print(f"finished {home}", flush=True)


async def queue(runs, state):
    slots = asyncio.Semaphore(SLOTS)
    pushes = asyncio.Lock()

    async def run(job, home, patch):
        ticket = state / job["title"]
        async with slots:
            if not ticket.exists():
                async with pushes:
                    await submit(job, patch, ticket)
                await asyncio.sleep(30)
            await monitor(ticket)
        await download(job, home)
        ticket.unlink()

    pending = {}
    changes = {}
    assert runs, "expected runs on stdin"
    for args in runs:
        job, home, patch = prepare(*args)
        ticket = state / job["title"]
        previous = changes.setdefault(home.parent, patch)
        assert previous == patch, home.parent
        if home.exists():
            assert json.loads((home / "run.json").read_text())["job"] == job, home
            continue
        if ticket.exists():
            assert json.loads(ticket.read_text()) == job, ticket
        assert ticket not in pending, ticket
        pending[ticket] = job, home, patch
    for arm, patch in changes.items():
        arm.mkdir(exist_ok=True)
        (arm / "change.patch").write_text(patch)
    # Reattach to existing kernels before filling vacancies.
    async with asyncio.TaskGroup() as group:
        for ticket in sorted(pending, key=lambda path: not path.exists()):
            group.create_task(run(*pending[ticket]))


if __name__ == "__main__":
    if not __debug__:
        sys.exit("Run without -O for preflight checks")
    state = Path(git("rev-parse", "--git-common-dir"), "kaggle")
    state.mkdir(exist_ok=True)
    with (state / "lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        asyncio.run(queue([shlex.split(line) for line in sys.stdin if line.strip()], state))
