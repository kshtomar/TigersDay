import json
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
FILES = ["run.json", "run.log", "games.jsonl", "final.pt2"]


def git(*arguments):
    return subprocess.run(["git", *arguments], stdout=subprocess.PIPE, check=True, text=True).stdout


def kaggle(*arguments):
    # the CLI can hang on a network read
    command = ["perl", "-e", "alarm 300; exec @ARGV", sys.executable, "-m", "kaggle", "kernels", *arguments]
    return subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True).stdout


# None if the job is missing or Kaggle didn't answer
def status(slug):
    reply = kaggle("status", slug)
    return next((name for name in ("QUEUED", "RUNNING", "COMPLETE", "ERROR", "CANCEL") if f"Status.{name}" in reply), None)


def push(folder, slug):
    # a restart picks up a job already on Kaggle
    while status(slug) not in ("QUEUED", "RUNNING", "COMPLETE"):
        reply = kaggle("push", "-p", folder)
        print(reply, flush=True)
        if "successfully pushed" in reply:
            # Kaggle renames jobs whose title it can't use
            assert slug in reply
            return
        assert not reply or any(reason in reply for reason in BUSY)
        # retrying sooner extends the rate limit
        time.sleep(600)


def wait(slug):
    state = None
    while state not in ("COMPLETE", "ERROR", "CANCEL"):
        # a new job can look missing at first
        time.sleep(120)
        state = status(slug)
    assert state == "COMPLETE", f"see https://www.kaggle.com/code/{slug}"


def fetch(slug, folder, files):
    # Kaggle sends its own log last
    while "log downloaded" not in kaggle("output", slug, "-p", folder, "--file-pattern", "|".join(files)):
        time.sleep(60)


def change(branch):
    base = git("merge-base", "origin/main", branch).strip()
    # results committed on the branch aren't part of the change
    return base, git("diff", "--binary", base, branch, "--", ".", ":!data")


# runs a command on Kaggle, on the branch's code, and saves its files to home
def run(slug, branch, command, home, files):
    base, patch = change(branch)
    job = dict(slug=slug, repo=REPO, base=base, commit=git("rev-parse", branch).strip(), command=command, patch=patch)
    # the title must match the slug
    title = slug.split("/")[1]
    assert len(title) <= 50
    metadata = dict(id=slug, title=title, code_file="kernel.py", language="python", kernel_type="script", is_private=True, enable_internet=True)
    with tempfile.TemporaryDirectory() as folder:
        Path(folder, "kernel.py").write_text(f"JOB = {job!r}\n{Path('lab/kernel.py').read_text()}")
        Path(folder, "kernel-metadata.json").write_text(json.dumps(metadata))
        push(folder, slug)
    wait(slug)
    with tempfile.TemporaryDirectory() as folder:
        fetch(slug, folder, files)
        record = json.loads(Path(folder, "run.json").read_text())
        # not an older job under this name
        assert (record["commit"], record["command"]) == (job["commit"], job["command"])
        home.mkdir(parents=True)
        for file in files:
            shutil.copy(Path(folder, file), home)


def launch(name, branch, seed, curriculum, panel):
    home = EXPERIMENTS / name
    assert not (home / seed).exists()
    # write down the prediction first
    assert (home / "README.md").exists()
    _, patch = change(branch)
    if patch:
        # changed code is a new experiment
        assert not (home / "change.patch").exists() or (home / "change.patch").read_text() == patch
        (home / "change.patch").write_text(patch)
    command = f"from lab.experiment import *; experiment('/kaggle/working', {seed}, {curriculum}, {panel})"
    run(f"{OWNER}/tigersday-{name}-{seed}", branch, command, home / seed, FILES)


# python -m lab.kaggle wide-value-5p6m wide-value 520100 "scaled(5.6e6, 50)" v16 v17 v18 v19beta
if __name__ == "__main__":
    name, branch, seed, curriculum, *panel = sys.argv[1:]
    launch(name, branch, seed, curriculum, panel)
