import json
import sys
from itertools import combinations
from pathlib import Path

from ai.batch import pool
from ai.neural import MANIFEST
from ai.play import Player
from ai.train import WORKERS
from lab.experiment import SIMULATIONS
from lab.kaggle import FILES, package, queue
from lab.match import load, match, save
from lab.rating import rate

TOURNAMENTS = Path("data/tournament")
ANCHOR = "v13"
ANCHOR_ELO = 1400
# networks further apart than this teach little
WINDOW = 300
PAIRS = 100
# Kaggle runs this many CPU jobs per account
SHARDS = 5


# releases close in estimated strength
def matchups(names):
    estimates = {name: MANIFEST[name]["estimated_elo"] for name in names}
    return [(first, second) for first, second in combinations(names, 2) if abs(estimates[first] - estimates[second]) <= WINDOW]


# one shard's matchups, on Kaggle
def play(folder, names, shard):
    networks = {name: Path(f"ai/models/pt2/{name}.pt2").read_bytes() for name in names}
    with pool(WORKERS) as conns, open(Path(folder, "games.jsonl"), "w") as file:
        for first, second in matchups(names)[shard::SHARDS]:
            rows, replays = match(conns, networks, Player(first, SIMULATIONS), Player(second, SIMULATIONS), PAIRS)
            save(file, first, second, rows, replays)
            file.flush()
            print(f"{first} vs {second} | {sum(map(sum, rows))} of {2 * len(rows)} won by {first}", flush=True)


def standings(folder):
    results = {}
    for path in sorted(folder.glob("*/games.jsonl")):
        results |= load(path)
    ratings, mysore, slope = rate(results, ANCHOR, linear=True)
    ratings[ANCHOR] = 0.0, 0.0
    ratings = {name: (ANCHOR_ELO + gain, error) for name, (gain, error) in sorted(ratings.items(), key=lambda item: -item[1][0])}
    (folder / "ratings.json").write_text(json.dumps(dict(ratings=ratings, mysore=mysore, slope=slope), indent=1))
    for name, (elo, error) in ratings.items():
        print(f"{name:8} {elo:6.0f} ± {error:2.0f}")
    print(f"Mysore advantage {mysore[0]:.0f} ± {mysore[1]:.0f} at {ANCHOR}, changing {slope[0]:+.3f} ± {slope[1]:.3f} per Elo")


# every release, played on Kaggle from the checked out commit
def tournament(date, hours):
    folder = TOURNAMENTS / date
    folder.mkdir(exist_ok=True)
    names = list(MANIFEST)
    (folder / "config.json").write_text(json.dumps(dict(names=names, window=WINDOW, pairs=PAIRS, simulations=SIMULATIONS, anchor=[ANCHOR, ANCHOR_ELO]), indent=1))

    jobs = []
    for shard in range(SHARDS):
        command = f"from lab.tournament import play; play('/kaggle/working', {names}, {shard})"
        jobs.append((package(f"tigersday-tournament-{date}-{shard}", "HEAD", command), folder / f"shard-{shard}", FILES))
    queue(jobs, hours)
    standings(folder)


# python -m lab.tournament 20261221 4 gives up after 4 hours
if __name__ == "__main__":
    tournament(sys.argv[1], float(sys.argv[2]))
