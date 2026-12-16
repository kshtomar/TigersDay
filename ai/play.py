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
    """Play from start with (british, mysore) players, sampling moves by visits for the first cutoff moves.

    Return the winner, the replay of moves and luck outcome indices from start, and every searched position.
    """
    rng = random.Random(seed)
    np_rng = np.random.default_rng(seed)
    trees = [MCTS(player.model, depsilon=player.noise) for player in players]
    # one player on both sides searches one tree, as self-play
    if players[0] is players[1]:
        trees[1] = trees[0]
    for tree in trees:
        tree.rng, tree.np_rng = rng, np_rng

    state = copy_from(start)
    replay, positions = [], []
    while True:
        # the search also resolves luck before judging a winner
        while state.is_luck:
            outcomes = get_luck_outcomes(state)
            replay.append(rng.randrange(len(outcomes)))
            state = outcomes[replay[-1]]
        if winner := get_state_winner(state):
            return winner, replay, positions
        side = int(state.to_move == 1)
        player, tree = players[side], trees[side]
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
        state = get_next_state(state, move)
