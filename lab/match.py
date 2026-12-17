from ai.batch import run
from ai.curriculum import stage_full_game
from ai.play import Player

# the evaluation settings of lab/Protocol.md
SIMULATIONS = 400
# moves played at temperature 1 before every move turns greedy
CUTOFF = 6
# every past evaluation started its seeds here
SEED = 940100

BRITISH, MYSORE = 1, -1


# per seed, whether first won as Mysore and as British; playing each seed both ways cancels faction advantage
def match(pool, first, second, pairs):
    networks = {"first": first, "second": second}
    ours, theirs = Player("first", SIMULATIONS), Player("second", SIMULATIONS)
    start = stage_full_game()
    seeds = range(SEED, SEED + pairs)
    # play takes the British player first
    as_mysore = [(start, (theirs, ours), seed, CUTOFF) for seed in seeds]
    as_british = [(start, (ours, theirs), seed, CUTOFF) for seed in seeds]
    winners = [winner for winner, _, _ in run(pool, networks, as_mysore + as_british)]
    return [[mysore == MYSORE, british == BRITISH] for mysore, british in zip(winners[:pairs], winners[pairs:])]
