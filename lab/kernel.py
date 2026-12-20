# runs on Kaggle, where lab/kaggle.py writes JOB above this line
import json
import os
import subprocess
import sys
import time
from pathlib import Path

# outside /kaggle/working, so the code isn't saved with the results
REPO = Path("/tmp/repo")
OUTPUT = Path("/kaggle/working")


def call(*command, **options):
    subprocess.run(command, cwd=REPO, check=True, **options)


REPO.mkdir()
call("git", "init", "-q")
call("git", "fetch", "-q", "--depth", "1", JOB["repo"], JOB["base"])
call("git", "checkout", "-q", "FETCH_HEAD")
if JOB["patch"]:
    call("git", "apply", input=JOB["patch"], text=True)
pins = [line for line in (REPO / "requirements-dev.txt").read_text().splitlines() if line.startswith(("Cython", "greenlet"))]
call(sys.executable, "-m", "pip", "install", "-q", *pins)
call(sys.executable, "-m", "ai.native.build", "build_ext", "--inplace", stdout=subprocess.DEVNULL)

cpu = next(line for line in open("/proc/cpuinfo") if "model name" in line).split(": ")[1].strip()
start = time.time()
env = dict(os.environ, OMP_NUM_THREADS="1", MKL_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", PYTHONWARNINGS="ignore")
with open(OUTPUT / "run.log", "w") as log:
    command = [sys.executable, "-u", "-c", JOB["command"]]
    run = subprocess.Popen(command, cwd=REPO, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    # print too, for Kaggle's live log
    for line in run.stdout:
        line = f"{time.time() - start:6.0f}s {line}"
        log.write(line)
        print(line, end="", flush=True)
assert run.wait() == 0

del JOB["patch"]
record = dict(JOB, cpu=cpu, minutes=round((time.time() - start) / 60, 1), results=json.loads((OUTPUT / "results.json").read_text()))
(OUTPUT / "run.json").write_text(json.dumps(record))
