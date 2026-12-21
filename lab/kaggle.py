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
FILES = ["run.json", "games.jsonl"]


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


def push(job):
    # the title must match the slug
    metadata = dict(id=job["slug"], title=job["slug"].split("/")[1], code_file="kernel.py", language="python", kernel_type="script", is_private=True, enable_internet=True)
    with tempfile.TemporaryDirectory() as folder:
        Path(folder, "kernel.py").write_text(f"JOB = {job!r}\n{Path('lab/kernel.py').read_text()}")
        Path(folder, "kernel-metadata.json").write_text(json.dumps(metadata))
        reply = kaggle("push", "-p", folder)
    print(reply.strip(), flush=True)
    return "successfully pushed" in reply


def fetch(job, home, files):
    with tempfile.TemporaryDirectory() as folder:
        # Kaggle sends its own log last
        if "log downloaded" not in kaggle("output", job["slug"], "-p", folder, "--file-pattern", "|".join(files)):
            return False
        record = json.loads(Path(folder, "run.json").read_text())
        assert (record["commit"], record["command"]) == (job["commit"], job["command"]), f"{job['slug']} is an older run"
        home.mkdir()
        for file in files:
            shutil.copy(Path(folder, file), home)
        log = json.loads(Path(folder, job["slug"].split("/")[1] + ".log").read_text())
        (home / "run.log").write_text("".join(f"{line['time']:.0f}s {line['data']}" for line in log))
    print(f"finished {home}", flush=True)
    return True


# stops after the given hours, the same command picks up where it left off
def queue(jobs, hours):
    deadline = time.time() + hours * 3600
    # finished runs are skipped after a restart
    jobs = [run for run in jobs if not run[1].exists()]
    pushed, failed = set(), []
    while jobs and time.time() < deadline:
        for run in list(jobs):
            job, home, files = run
            slug = job["slug"]
            state = kaggle("status", slug)
            broken = "Status.ERROR" in state or "Status.CANCEL" in state
            # a refused push leaves a job that was never run, which is a 404
            missing = "'kernels.get' was denied" in state or "404 Client Error" in state
            if broken and slug in pushed:
                failed.append(slug)
                jobs.remove(run)
            elif "Status.COMPLETE" in state and fetch(job, home, files):
                jobs.remove(run)
            # pushing a running job would restart it
            elif broken or missing:
                if not push(job):
                    # whatever the reason, let another job try next round
                    jobs.remove(run)
                    jobs.append(run)
                    break
                pushed.add(slug)
        # refused pushes count towards the rate limit, and new jobs look missing at first
        time.sleep(300)
    unfinished = [job["slug"] for job, _, _ in jobs]
    assert not failed and not unfinished, f"failed {failed}, unfinished {unfinished}"


# python -m lab.kaggle 8 < runs.txt gives up after 8 hours, one run per line:
# wide-value/5p6m wide-value 520100 "scaled(5.6e6, 50)" v16 v17 v18 v19beta
if __name__ == "__main__":
    queue([prepare(*shlex.split(line)) for line in sys.stdin], float(sys.argv[1]))
