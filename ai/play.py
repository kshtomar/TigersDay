import random
from dataclasses import dataclass

import numpy as np

from ai.mcts import choose_move
from ai.native._search import Search
from game.constants import MYSORE_CARD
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


class Game:
    def __init__(self, start, players, seed, cutoff):
        assert len(players) in (1, 2)
        self.rng = random.Random(seed)
        self.np_rng = np.random.default_rng(seed)
        self.players = players
        self.trees = [Search(self.rng, self.np_rng) for _ in players]
        # one player plays itself on one tree
        if len(players) == 1:
            self.players, self.trees = players * 2, self.trees * 2
        self.cutoff = cutoff
        self.replay, self.positions = [], []
        self.enter(copy_from(start))

    # the search also resolves luck before judging a winner
    def roll(self, state):
        while state.is_luck:
            outcomes = get_luck_outcomes(state)
            self.replay.append(self.rng.randrange(len(outcomes)))
            state = outcomes[self.replay[-1]]
        return state

    def enter(self, state):
        self.state = self.roll(state)
        self.winner = get_state_winner(self.state)
        if self.winner:
            return
        side = int(self.state.to_move == MYSORE_CARD)
        player, self.tree = self.players[side], self.trees[side]
        self.model = player.model
        self.tree.update_root(self.state)
        self.full = self.rng.random() < player.full
        if self.full:
            self.tree.start(self.state, player.simulations, player.noise)
        else:
            self.tree.start(self.state, player.simulations // FAST, 0.0)

    def move(self):
        temperature = 1.0 if len(self.positions) < self.cutoff else 0.0
        move, policy = choose_move(self.tree.moves, self.tree.visits, temperature, self.np_rng)
        self.positions.append(Position(self.state.vector.copy(), get_legal_moves(self.state), policy, self.tree.value, self.full))
        self.replay.append(move)
        self.enter(get_next_state(self.state, move))

    # plays until its tree has a position for the network, or the game is won
    def advance(self):
        while not self.winner and not self.tree.advance():
            self.move()

    @property
    def result(self):
        return self.winner, self.replay, self.positions


def play(start, players, seed, cutoff):
    game = Game(start, players, seed, cutoff)
    game.advance()
    while not game.winner:
        game.tree.judge(*game.model.predict(game.tree.leaf))
        game.advance()
    return game.result
