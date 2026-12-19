from ai.batch import run
from ai.curriculum import stage_full_game
from ai.play import Player

# set by lab/Protocol.md
SIMULATIONS = 400
TEMPERATURE_CUTOFF = 6
# same seeds as past evaluations
SEED = 940100

BRITISH, MYSORE = 1, -1


def match(pool, first, second, pairs):
    networks = {"first": first, "second": second}
    ours, theirs = Player("first", SIMULATIONS), Player("second", SIMULATIONS)
    start = stage_full_game()
    # play each seed from both sides to cancel faction advantage
    seeds = range(SEED, SEED + pairs)
    # players are ordered British, Mysore
    as_mysore = [(start, (theirs, ours), seed, TEMPERATURE_CUTOFF) for seed in seeds]
    as_british = [(start, (ours, theirs), seed, TEMPERATURE_CUTOFF) for seed in seeds]
    winners = [winner for winner, _, _ in run(pool, networks, as_mysore + as_british)]
    return [[mysore == MYSORE, british == BRITISH] for mysore, british in zip(winners[:pairs], winners[pairs:])]
