import json
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from lab.experiment import EXPERIMENTS

REPO = "https://github.com/kshtomar/TigersDay"
OWNER = "krishs1234"
FILES = "run.json|games.jsonl|final.pt2"
# Kaggle runs this many CPU jobs per account
SLOTS = 5
FAILED = "ERROR", "CANCEL_ACKNOWLEDGED"


def git(*arguments):
    return subprocess.run(["git", *arguments], stdout=subprocess.PIPE, check=True, text=True).stdout


def kaggle(*arguments):
    # the CLI can hang on a network read
    command = ["perl", "-e", "alarm 300; exec @ARGV", sys.executable, "-m", "kaggle", "kernels", *arguments]
    return subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True).stdout


def change(branch):
    base = git("merge-base", "origin/main", branch).strip()
    # results committed on the branch aren't part of the change
    return base, git("diff", "--binary", base, branch, "--", ".", ":!data")


# a command to run on the branch's code
def package(title, branch, command):
    # Kaggle renames jobs whose title it can't use
    assert len(title) <= 50 and re.fullmatch("[a-z0-9]+(-[a-z0-9]+)*", title), title
    base, patch = change(branch)
    return dict(slug=f"{OWNER}/{title}", repo=REPO, base=base, commit=git("rev-parse", branch).strip(), command=command, patch=patch)


# an experiment's job and its folder
def prepare(name, branch, seed, curriculum, *panel):
    experiment, arm = name.split("/")
    # write down the prediction first
    assert (EXPERIMENTS / experiment / "README.md").exists(), f"{experiment} has no README.md"
    home = EXPERIMENTS / experiment / arm
    home.mkdir(exist_ok=True)
    _, patch = change(branch)
    if patch:
        # once it has results, changed code is a new arm
        assert not list(home.glob("*/run.json")) or (home / "change.patch").read_text() == patch, f"{name} changed code"
        (home / "change.patch").write_text(patch)
    command = f"from lab.experiment import *; experiment('/kaggle/working', {seed}, {curriculum}, {panel})"
    return package(f"{experiment}-{arm}-{seed}", branch, command), home / seed


# None if Kaggle didn't answer
def status(slug):
    reply = kaggle("status", slug)
    # a refused push leaves a job that was never run, which is a 404
    if "'kernels.get' was denied" in reply or "404 Client Error" in reply:
        return "MISSING"
    found = re.search(r"Status\.(\w+)", reply)
    return found and found[1]


# whether it started, or has to wait
def push(job):
    # the title must match the slug
    metadata = dict(id=job["slug"], title=job["slug"].split("/")[1], code_file="kernel.py", language="python", kernel_type="script", is_private=True, enable_internet=True)
    with tempfile.TemporaryDirectory() as folder:
        Path(folder, "kernel.py").write_text(f"JOB = {job!r}\n{Path('lab/kernel.py').read_text()}")
        Path(folder, "kernel-metadata.json").write_text(json.dumps(metadata))
        reply = kaggle("push", "-p", folder)
    print(reply.strip(), flush=True)
    busy = "session count" in reply or "429 Client Error" in reply
    assert busy or "successfully pushed" in reply, f"{job['slug']} wasn't pushed"
    return not busy


# whether Kaggle sent everything
def fetch(job, home):
    folder = Path(tempfile.mkdtemp())
    # its own log comes last
    if "log downloaded" not in kaggle("output", job["slug"], "-p", folder, "--file-pattern", FILES):
        return False
    log = folder / f"{job['slug'].split('/')[1]}.log"
    (folder / "run.log").write_text("".join(f"{line['time']:.0f}s {line['data']}" for line in json.loads(log.read_text())))
    log.unlink()
    # written when a job succeeds
    assert (folder / "run.json").exists(), f"{job['slug']} failed, see {folder}/run.log"
    record = json.loads((folder / "run.json").read_text())
    assert (record["commit"], record["command"]) == (job["commit"], job["command"]), f"{job['slug']} is an older run"
    shutil.copytree(folder, home)
    print(f"finished {home}", flush=True)
    return True


# stops at the first surprise, the same command carries on and retries failed jobs
def queue(jobs, hours):
    jobs = [(job, home) for job, home in jobs if not home.exists()]
    started, answered, resume = {}, time.time(), 0
    while jobs:
        for job, home in list(jobs):
            slug = job["slug"]
            if slug not in started and (len(started) == SLOTS or time.time() < resume):
                continue
            state = status(slug)
            if state:
                answered = time.time()
            if state in ("MISSING", *FAILED) and slug not in started:
                if push(job):
                    started[slug] = time.time()
                else:
                    # another session has the slot, and refused pushes count towards the rate limit
                    resume = time.time() + 600
            elif state in ("COMPLETE", *FAILED):
                if fetch(job, home):
                    jobs.remove((job, home))
                    started.pop(slug, None)
            elif state:
                started.setdefault(slug, time.time())
                assert time.time() - started[slug] < hours * 3600, f"{slug} is taking over {hours} hours"
        assert time.time() - answered < 900, "Kaggle stopped answering"
        time.sleep(60)


# python -m lab.kaggle 3 < runs.txt, if no run should take over 3 hours, one run per line:
# wide-value/5p6m wide-value 520100 "scaled(5.6e6, 50)" v16 v17 v18 v19beta
if __name__ == "__main__":
    queue([prepare(*shlex.split(line)) for line in sys.stdin], float(sys.argv[1]))
