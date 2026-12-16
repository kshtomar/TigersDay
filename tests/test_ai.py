import random
import unittest

import numpy as np
import torch

from ai.native._mcts import MCTS as NativeMCTS
from ai.native._policy import mask_normalize
from ai.mcts import MCTS
from ai.neural import AlphaTiger
from ai.play import Player, play
from ai.train import stage_end_game, stage_full_game, stage_mid_game
from game.constants import MOVE_VECTOR_LENGTH
from game.native._game import copy_from
import game.engine as Engine
import game.updater as Updater


class AITests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)

    def test_c_softmax_matches_numpy(self):
        rng = np.random.default_rng(141)
        for scale in (0.05, 1, 100):
            for _ in range(100):
                logits = (rng.standard_normal(MOVE_VECTOR_LENGTH) * scale).astype(np.float32)
                mask = rng.random(MOVE_VECTOR_LENGTH) < 0.1
                policy = np.where(mask, logits, -np.inf)
                policy = np.exp(policy - policy.max())
                policy /= policy.sum()
                moves, priors = mask_normalize(logits, mask)
                np.testing.assert_array_equal(moves, np.flatnonzero(policy > 0))
                np.testing.assert_allclose(priors, policy[moves], atol=1e-6, rtol=1e-5)

    def test_native_search_matches_python(self):
        torch.manual_seed(74)
        model = AlphaTiger().eval()
        for factory, budget in ((stage_end_game, 800), (stage_mid_game, 800), (stage_full_game, 4000)):
            random.seed(71)
            np.random.seed(71)
            state = factory()
            random.seed(72)
            np.random.seed(72)
            reference = MCTS(model).search(state, budget)
            random.seed(72)
            np.random.seed(72)
            stack = [(reference, NativeMCTS(model).search(copy_from(state), budget))]
            while stack:
                a, b = stack.pop()
                self.assertEqual(a.visit_count, b.visit_count)
                np.testing.assert_allclose(a.eval, b.eval, atol=1e-6, rtol=1e-5)
                np.testing.assert_array_equal(a.state.vector, b.state.vector)
                self.assertEqual((a.state.bluck, a.state.mluck), (b.state.bluck, b.state.mluck))
                slots = [i for i, child in enumerate(a._children) if child is not None]
                self.assertEqual(slots, [i for i, child in enumerate(b._children) if child is not None])
                if slots and not a.state.is_luck:
                    np.testing.assert_array_equal(np.asarray(a._moves), np.asarray(b._moves))
                    np.testing.assert_allclose(np.asarray(a._priors), np.asarray(b._priors), atol=1e-6, rtol=1e-5)
                    np.testing.assert_array_equal(np.asarray(a._visits), np.asarray(b._visits))
                stack.extend((a._children[i], b._children[i]) for i in slots)

    def games(self):
        torch.manual_seed(31)
        player = Player(AlphaTiger().eval(), 20, full=0.5, noise=0.25)
        random.seed(32)
        np.random.seed(32)
        for factory in (stage_full_game, stage_end_game):
            start = factory()
            # self-play, then a match between different networks
            yield start, (player, player)
            yield start, (player, Player(AlphaTiger().eval(), 10))

    def test_seed_repeats_game(self):
        for start, players in self.games():
            winner, replay, positions = play(start, players, 5, 8)
            again, replayed, repeated = play(start, players, 5, 8)
            self.assertEqual((winner, replay), (again, replayed))
            np.testing.assert_array_equal([p.policy for p in positions], [p.policy for p in repeated])
            self.assertEqual([p.value for p in positions], [p.value for p in repeated])
            self.assertNotEqual(replay, play(start, players, 6, 8)[1])

    def test_played_games_follow_reference_rules(self):
        for start, players in self.games():
            winner, replay, positions = play(start, players, 7, 8)
            state, searched = start, iter(positions)
            for move in replay:
                if state.is_luck:
                    state = Updater.get_luck_outcomes(state)[move]
                    continue
                position = next(searched)
                legal = Engine.get_legal_moves(state)
                np.testing.assert_array_equal(position.vector, state.vector)
                np.testing.assert_array_equal(position.legal, legal)
                self.assertTrue(legal[move])
                self.assertTrue(legal[position.policy > 0].all())
                self.assertAlmostEqual(position.policy.sum(), 1, places=5)
                self.assertEqual(Updater.get_state_winner(state), 0)
                state = Updater.get_next_state(state, move)
            self.assertIsNone(next(searched, None))
            self.assertFalse(state.is_luck)
            self.assertEqual(Updater.get_state_winner(state), winner)


if __name__ == "__main__":
    unittest.main()
