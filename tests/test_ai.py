import random
import unittest

import numpy as np
import torch

from ai.native._mcts import MCTS as NativeMCTS
from ai.native._policy import mask_normalize
from ai.mcts import MCTS
from ai.neural import AlphaTiger
from ai.train import stage_end_game, stage_full_game, stage_mid_game
from game.constants import MOVE_VECTOR_LENGTH
from game.native._game import copy_from


class AITests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)

    def test_legal_policy_matches_full_fp32_normalization(self):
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

    def test_native_tree_parity(self):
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


if __name__ == "__main__":
    unittest.main()
