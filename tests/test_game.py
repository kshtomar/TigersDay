import json
import unittest
from pathlib import Path

import numpy as np

from game.constants import EDGE_DESTS, EDGE_SOURCES, EDGES, NO_UNIT, NODES
from game.state import GameState
import game.engine as Engine
import game.updater as Updater
import game.replay as Replay
import game.native._game as Native
from game.native._game import copy_from


def start():
    state = GameState()
    state.default_setup()
    return state


class GameTests(unittest.TestCase):
    def same(self, a, b):
        for name, value in vars(a).items():
            if name == "vector":
                np.testing.assert_array_equal(value, b.vector)
                self.assertFalse(np.shares_memory(value, b.vector))
            else:
                self.assertEqual(value, getattr(b, name))

    def test_native_transitions_match_every_legal_action(self):
        rng = np.random.default_rng(96)
        for _ in range(8):
            state = start()
            while not Updater.get_state_winner(state):
                native = copy_from(state)
                self.same(state, native)
                if state.is_luck:
                    expected = Updater.get_luck_outcomes(state)
                    actual = Native.get_luck_outcomes(native)
                else:
                    moves = np.flatnonzero(Engine.get_legal_moves(state))
                    np.testing.assert_array_equal(moves, Native.list_legal_moves(native))
                    expected = [Updater.get_next_state(state, move) for move in moves]
                    actual = [Native.get_next_state(native, move) for move in moves]
                self.assertEqual(len(expected), len(actual))
                for a, b in zip(expected, actual):
                    self.same(a, b)
                state = expected[int(rng.integers(len(expected)))]

    def test_native_legal_moves_on_tournament_games(self):
        for log in sorted(Path("data/tournament").glob("*/games.jsonl")):
            for line in log.read_text().splitlines()[:500]:
                for game in json.loads(line)["games"]:
                    for state in Replay.states(game["replay"]):
                        if not state.is_luck:
                            np.testing.assert_array_equal(Engine.get_legal_moves(state), Native.get_legal_moves(copy_from(state)))

    def test_native_rules_and_state_copy(self):
        # Random positions, including ones play never reaches
        rng = np.random.default_rng(84)
        for _ in range(1000):
            state = start()
            state.vector[:12] = rng.integers(0, 2, 12)
            for node, unit in enumerate(rng.integers(0, 4, NODES)):
                state.set_node_empty(node)
                if unit < 3:
                    state.vector[state.IDX_NODES_OFFSET + node * 3 + unit] = True
            state.turn = int(rng.integers(1, 5))
            state.bluck, state.mluck = map(int, rng.integers(0, 3, 2))
            # A battle starts with a move along an edge and sets both ends
            edge = int(rng.integers(EDGES))
            state.attacker, state.defender = ((int(EDGE_SOURCES[edge]), int(EDGE_DESTS[edge]))
                                              if rng.random() < 0.5 else (NO_UNIT, NO_UNIT))
            state.card_strength = int(rng.integers(0, 4))
            for strength in (-6, 0, 6):
                if state.is_battle:
                    self.assertEqual(Updater.is_battle_won(state, state.defender, strength),
                                     Native.is_battle_won(copy_from(state), state.defender, strength))
            for expected, actual in zip(Updater.get_luck_outcomes(state), Native.get_luck_outcomes(copy_from(state)), strict=True):
                self.same(expected, actual)
            for side in range(3):
                state.to_move = side
                mask = Engine.get_legal_moves(state)
                np.testing.assert_array_equal(mask, Native.get_legal_moves(copy_from(state)))
                np.testing.assert_array_equal(np.flatnonzero(mask), Native.list_legal_moves(copy_from(state)))
                self.assertEqual(Updater.get_state_winner(state), Native.get_state_winner(copy_from(state)))
            copied = state.copy()
            self.assertEqual(vars(state).keys(), vars(copied).keys())
            self.same(state, copied)


if __name__ == "__main__":
    unittest.main()
