import json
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
# refusals worth retrying, any other is a mistake
BUSY = ["session count", "429", "rate limited", "500 Server Error", "NameResolution", "ConnectionError", "timed out"]
# Kaggle runs this many CPU jobs per account
SLOTS = 5
FILES = ["run.json", "games.jsonl"]


def git(*arguments):
    return subprocess.run(["git", *arguments], stdout=subprocess.PIPE, check=True, text=True).stdout


def kaggle(*arguments):
    # the CLI can hang on a network read
    command = ["perl", "-e", "alarm 300; exec @ARGV", sys.executable, "-m", "kaggle", "kernels", *arguments]
    return subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True).stdout


# None if Kaggle didn't answer
def status(slug):
    reply = kaggle("status", slug)
    if "'kernels.get' was denied" in reply or "404" in reply:
        return "MISSING"
    return next((name for name in ("QUEUED", "RUNNING", "COMPLETE", "ERROR", "CANCEL") if f"Status.{name}" in reply), None)


def change(branch):
    base = git("merge-base", "origin/main", branch).strip()
    # results committed on the branch aren't part of the change
    return base, git("diff", "--binary", base, branch, "--", ".", ":!data")


# a command to run on the branch's code
def package(title, branch, command):
    assert len(title) <= 50, title
    base, patch = change(branch)
    return dict(slug=f"{OWNER}/{title}", repo=REPO, base=base, commit=git("rev-parse", branch).strip(), command=command, patch=patch)


# an experiment's job, its folder and the files to keep
def prepare(name, branch, seed, curriculum, *panel):
    experiment, arm = name.split("/")
    # write down the prediction first
    assert (EXPERIMENTS / experiment / "README.md").exists(), f"{experiment} has no README.md"
    home = EXPERIMENTS / experiment / arm
    home.mkdir(exist_ok=True)
    _, patch = change(branch)
    if patch:
        # changed code is a new arm
        assert not (home / "change.patch").exists() or (home / "change.patch").read_text() == patch, f"{name} changed code"
        (home / "change.patch").write_text(patch)
    command = f"from lab.experiment import *; experiment('/kaggle/working', {seed}, {curriculum}, {panel})"
    return package(f"tigersday-{experiment}-{arm}-{seed}", branch, command), home / seed, [*FILES, "final.pt2"]


# whether the job is on Kaggle
def push(job):
    slug = job["slug"]
    state = status(slug)
    # pushing again would restart a running job
    if state not in ("MISSING", "ERROR", "CANCEL"):
        return state is not None
    # the title must match the slug
    metadata = dict(id=slug, title=slug.split("/")[1], code_file="kernel.py", language="python", kernel_type="script", is_private=True, enable_internet=True)
    with tempfile.TemporaryDirectory() as folder:
        Path(folder, "kernel.py").write_text(f"JOB = {job!r}\n{Path('lab/kernel.py').read_text()}")
        Path(folder, "kernel-metadata.json").write_text(json.dumps(metadata))
        reply = kaggle("push", "-p", folder)
    print(reply.strip(), flush=True)
    if "successfully pushed" in reply:
        # Kaggle renames jobs whose title it can't use
        assert slug in reply
        return True
    assert not reply or any(reason in reply for reason in BUSY)
    return False


# whether the results are this job's, not an older one's under its name
def fetch(job, home, files):
    with tempfile.TemporaryDirectory() as folder:
        # Kaggle sends its own log last
        while "log downloaded" not in kaggle("output", job["slug"], "-p", folder, "--file-pattern", "|".join(files)):
            time.sleep(60)
        record = json.loads(Path(folder, "run.json").read_text())
        if (record["commit"], record["command"]) != (job["commit"], job["command"]):
            return False
        home.mkdir()
        for file in files:
            shutil.copy(Path(folder, file), home)
        log = json.loads(Path(folder, job["slug"].split("/")[1] + ".log").read_text())
        (home / "run.log").write_text("".join(f"{line['time']:.0f}s {line['data']}" for line in log))
    return True


def queue(jobs):
    # finished runs are skipped after a restart
    waiting = [(job, home, files) for job, home, files in jobs if not home.exists()]
    running, failed, retry = [], [], 0
    while waiting or running:
        for job, home, files in list(running):
            state = status(job["slug"])
            # a new job can look missing at first
            if state not in ("COMPLETE", "ERROR", "CANCEL"):
                continue
            running.remove((job, home, files))
            if state == "COMPLETE" and fetch(job, home, files):
                print(f"finished {home}", flush=True)
            else:
                failed.append(f"https://www.kaggle.com/code/{job['slug']}")
                print(f"failed {failed[-1]}", flush=True)
        while waiting and len(running) < SLOTS and time.time() >= retry:
            if push(waiting[0][0]):
                running.append(waiting.pop(0))
            else:
                # retrying sooner extends the rate limit
                retry = time.time() + 600
        time.sleep(120)
    assert not failed, failed


# python -m lab.kaggle < runs.txt, one run per line:
# wide-value/5p6m wide-value 520100 "scaled(5.6e6, 50)" v16 v17 v18 v19beta
if __name__ == "__main__":
    queue([prepare(*shlex.split(line)) for line in sys.stdin])
