# The launcher prepends job and patch.
import json
import os
import subprocess
import sys
import time
from pathlib import Path

output = Path("/kaggle/working")
start = time.time()
os.chdir("/tmp")


def call(*args, **kwargs):
    subprocess.run(args, check=True, **kwargs)


call("git", "init", "-q", "repo")
os.chdir("repo")
call("git", "fetch", "-q", "--depth=1", "https://github.com/kshtomar/TigersDay", job["base"])
call("git", "checkout", "-q", "FETCH_HEAD")
if patch:
    call("git", "apply", input=patch, text=True)
pins = Path("requirements-dev.txt").read_text().splitlines()
call(sys.executable, "-m", "pip", "install", "-q", *(p for p in pins if p.startswith(("Cython", "greenlet"))))
call(sys.executable, "-m", "ai.native.build", "build_ext", "--inplace", stdout=subprocess.DEVNULL)

os.environ.update(OMP_NUM_THREADS="1", MKL_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
command = f"from lab.experiment import experiment, scaled; experiment('{output}', {job['seed']}, scaled({job['budget']}, {job['sims']}), {job['panel']})"
with (output / "run.log").open("w") as log:
    process = subprocess.Popen([sys.executable, "-u", "-c", command], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    for line in process.stdout:
        log.write(line)
        print(line, end="", flush=True)
    status = process.wait()
    if status:
        sys.exit(status)

cpu = next(line for line in open("/proc/cpuinfo") if "model name" in line).partition(":")[2].strip()
results = json.loads((output / "results.json").read_text())
record = dict(job=job, cpu=cpu, minutes=(time.time() - start) / 60, results=results)
(output / "run.json").write_text(json.dumps(record))
