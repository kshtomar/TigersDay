import json

from ai.batch import run
from ai.curriculum import stage_full_game
from game.constants import BRITISH_WIN, MYSORE_WIN

# set by lab/Protocol.md
TEMPERATURE_CUTOFF = 6
# same seeds as past evaluations
SEED = 940100


def match(pool, networks, first, second, pairs):
    start = stage_full_game()
    # play each seed from both sides to cancel faction advantage
    seeds = range(SEED, SEED + pairs)
    # British player first
    sides = (first, second), (second, first)
    jobs = [(start, players, seed, TEMPERATURE_CUTOFF) for seed in seeds for players in sides]
    games = run(pool, networks, jobs)
    winners = [winner for winner, _, _ in games]
    replays = [replay for _, replay, _ in games]
    # first's wins as British, as Mysore
    rows = [[british == BRITISH_WIN, mysore == MYSORE_WIN] for british, mysore in zip(winners[::2], winners[1::2])]
    return rows, list(zip(replays[::2], replays[1::2]))


# one line per seed, with both games' moves and luck
def save(file, first, second, rows, replays):
    for row, pair in zip(rows, replays, strict=True):
        file.write(json.dumps(dict(first=first, second=second, wins=row, replays=pair)) + "\n")


# who played who to their match results
def load(path):
    results = {}
    for line in open(path):
        game = json.loads(line)
        results.setdefault((game["first"], game["second"]), []).append(game["wins"])
    return results
