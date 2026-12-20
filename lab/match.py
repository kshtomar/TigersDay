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
    # players are ordered British, Mysore
    as_mysore = [(start, (second, first), seed, TEMPERATURE_CUTOFF) for seed in seeds]
    as_british = [(start, (first, second), seed, TEMPERATURE_CUTOFF) for seed in seeds]
    winners = [winner for winner, _, _ in run(pool, networks, as_mysore + as_british)]
    return [[mysore == MYSORE_WIN, british == BRITISH_WIN] for mysore, british in zip(winners[:pairs], winners[pairs:])]
