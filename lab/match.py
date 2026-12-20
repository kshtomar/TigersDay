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
    winners = [winner for winner, _, _ in run(pool, networks, jobs)]
    # first's wins as British, as Mysore
    return [[british == BRITISH_WIN, mysore == MYSORE_WIN] for british, mysore in zip(winners[::2], winners[1::2])]
