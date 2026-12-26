import random
from dataclasses import dataclass

import numpy as np

from ai.native._mcts import MCTS
from game.constants import MYSORE_CARD
from game.native._game import copy_from, get_legal_moves, get_luck_outcomes, get_next_state, get_state_winner

# fast searches spend this fraction of the simulations
FAST = 5
# below this a searched value is too rough to learn from
SURPRISE_VISITS = 10


@dataclass
class Player:
    model: object
    simulations: int
    # fraction of moves searched in full, the rest searched fast without noise
    full: float = 1.0
    # dirichlet weight on full searches
    noise: float = 0.0


@dataclass
class Surprise:
    vector: np.ndarray
    value: float
    # how far search moved from the network's value
    gap: float


@dataclass
class Position:
    vector: np.ndarray
    legal: np.ndarray
    # root visit distribution
    policy: np.ndarray
    value: float
    full: bool
    surprise: Surprise | None


# the position inside the tree that search changed its mind about most
def find_surprise(tree):
    nodes = [node for node in tree.table.values() if node is not tree.root and node.is_expanded
             and node.visit_count >= SURPRISE_VISITS and not node.state.is_luck]
    if not nodes:
        return None
    node = max(nodes, key=lambda node: abs(node.eval - node.utility))
    return Surprise(node.state.vector.copy(), node.eval, abs(node.eval - node.utility))


def play(start, players, seed, cutoff):
    assert len(players) in (1, 2)
    rng = random.Random(seed)
    np_rng = np.random.default_rng(seed)
    trees = [MCTS(player.model, depsilon=player.noise) for player in players]
    for tree in trees:
        tree.rng, tree.np_rng = rng, np_rng
    # one player plays itself on one tree
    if len(players) == 1:
        players, trees = players * 2, trees * 2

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
        side = int(state.to_move == MYSORE_CARD)
        player, tree = players[side], trees[side]
        tree.update_root(state)
        full = rng.random() < player.full
        temperature = 1.0 if len(positions) < cutoff else 0.0
        if full:
            move, policy = tree.find_move(state, player.simulations, temperature)
        else:
            move, policy = tree.find_move(state, player.simulations // FAST, temperature, depsilon=0.0)
        surprise = find_surprise(tree) if full else None
        positions.append(Position(state.vector.copy(), get_legal_moves(state), policy, tree.root.eval, full, surprise))
        replay.append(move)
        state = roll(get_next_state(state, move))
    return winner, replay, positions
