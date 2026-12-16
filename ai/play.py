import random
from dataclasses import dataclass

import numpy as np

from ai.native._mcts import MCTS
from game.native._game import copy_from, get_legal_moves, get_luck_outcomes, get_next_state, get_state_winner

# fast searches spend this fraction of the simulations
FAST = 5


@dataclass
class Player:
    model: object
    simulations: int
    # fraction of moves searched in full, the rest searched fast without noise
    full: float = 1.0
    # dirichlet weight on full searches
    noise: float = 0.0


@dataclass
class Position:
    vector: np.ndarray
    legal: np.ndarray
    # root visit distribution
    policy: np.ndarray
    value: float
    full: bool


def play(start, players, seed, cutoff):
    # one player plays itself, two play each other
    assert len(players) in (1, 2)
    rng = random.Random(seed)
    np_rng = np.random.default_rng(seed)
    trees = [MCTS(player.model, depsilon=player.noise) for player in players]
    for tree in trees:
        tree.rng, tree.np_rng = rng, np_rng

    replay, positions = [], []

    # the search also resolves luck before judging a winner
    def roll(state):
        while state.is_luck:
            outcomes = get_luck_outcomes(state)
            replay.append(rng.randrange(len(outcomes)))
            state = outcomes[replay[-1]]
        return state

    state = roll(copy_from(start))
    while not (winner := get_state_winner(state)):
        side = int(state.to_move == 1)
        # a single player plays itself on one tree
        player, tree = players[side % len(players)], trees[side % len(trees)]
        # keeps the subtree searched before the moves since this tree last searched
        tree.update_root(state)
        full = rng.random() < player.full
        temperature = float(len(positions) < cutoff)
        if full:
            move, policy = tree.find_move(state, player.simulations, temperature)
        else:
            move, policy = tree.find_move(state, player.simulations // FAST, temperature, depsilon=0.0)
        positions.append(Position(state.vector.copy(), get_legal_moves(state), policy, tree.root.eval, full))
        replay.append(move)
        state = roll(get_next_state(state, move))
    return winner, replay, positions
