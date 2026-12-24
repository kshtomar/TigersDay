import json
import os
import random
import tempfile
import unittest
from dataclasses import replace
from unittest.mock import patch

import numpy as np
import torch
from torch import nn

from ai.native._mcts import MCTS as NativeMCTS
from ai.native._policy import mask_normalize
from ai.native._search import Search
from ai.batch import playable, pool, run
from ai.mcts import MCTS
from ai.neural import AlphaTiger, export
from ai.play import Player, play
from ai.curriculum import END, FULL, from_manifest, stage_end_game, stage_full_game, stage_mid_game
from ai.train import buffer_size, continue_from, simturns, train
from game.constants import GAME_VECTOR_LENGTH, MOVE_VECTOR_LENGTH
from game.native._game import copy_from, get_legal_moves, get_luck_outcomes, get_next_state, get_state_winner


class BatchMean(nn.Module):
    def forward(self, x):
        return x[:, :1] / x.shape[0], x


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

    def test_search_matches_reference(self):
        torch.manual_seed(74)
        model = AlphaTiger().eval()
        rng = np.random.default_rng(75)
        for seed, simulations in enumerate((50, 50, 50, 400)):
            reference = MCTS(model)
            reference.rng, reference.np_rng = random.Random(seed), np.random.default_rng(seed)
            draws, np_draws = random.Random(seed), np.random.default_rng(seed)
            search = Search(draws, np_draws)
            state = copy_from(stage_full_game())
            # losing a card from an empty hand changes only the luck count
            state.british_cards[:] = seed % 2
            while not get_state_winner(state):
                noise = rng.choice((0.0, 0.25))
                reference.update_root(state)
                root = reference.search(state, simulations, noise)
                search.update_root(state)
                search.start(state, simulations, noise)
                while search.advance():
                    search.judge(*model.predict(search.leaf))
                np.testing.assert_array_equal(root._moves, search.moves)
                np.testing.assert_array_equal(root._visits, search.visits)
                np.testing.assert_allclose(root.eval, search.value, atol=1e-6, rtol=1e-5)
                # neither drew a random number more
                self.assertEqual(reference.rng.getstate(), draws.getstate())
                self.assertEqual(reference.np_rng.bit_generator.state, np_draws.bit_generator.state)
                # any legal move, so some lead to positions neither tree has seen
                state = get_next_state(state, rng.choice(np.flatnonzero(get_legal_moves(state))))
                while state.is_luck:
                    state = rng.choice(get_luck_outcomes(state))

    def games(self):
        torch.manual_seed(31)
        networks = {"first": AlphaTiger().eval(), "second": AlphaTiger().eval()}
        player = Player("first", 20, full=0.5, noise=0.25)
        random.seed(32)
        np.random.seed(32)
        starts = [stage_full_game(), stage_end_game()]
        # self-play, then a match between different networks
        return networks, [(start, players) for start in starts for players in ((player,), (player, Player("second", 10)))]

    def test_seed_repeats_game(self):
        networks, games = self.games()
        for start, players in games:
            players = tuple(replace(player, model=networks[player.model]) for player in players)
            winner, replay, positions = play(start, players, 5, 8)
            again, replayed, repeated = play(start, players, 5, 8)
            self.assertEqual((winner, replay), (again, replayed))
            np.testing.assert_array_equal([p.policy for p in positions], [p.policy for p in repeated])
            self.assertEqual([p.value for p in positions], [p.value for p in repeated])
            self.assertNotEqual(replay, play(start, players, 6, 8)[1])

    def test_batch_matches_play(self):
        networks, games = self.games()
        jobs = [(start, players, seed, 8) for seed in (5, 6, 7, 8) for start, players in games]
        # two workers each batch the evaluations of eight concurrent games
        with pool(2) as workers:
            results = run(workers, {name: export(network) for name, network in networks.items()}, jobs)
        for (start, players, seed, cutoff), (winner, replay, positions) in zip(jobs, results, strict=True):
            players = tuple(replace(player, model=networks[player.model]) for player in players)
            alone, replayed, repeated = play(start, players, seed, cutoff)
            self.assertEqual((winner, replay), (alone, replayed))
            np.testing.assert_array_equal([p.policy for p in positions], [p.policy for p in repeated])
            # traced batched calls and eager single-position calls round differently in the last bits
            np.testing.assert_allclose([p.value for p in positions], [p.value for p in repeated], rtol=0, atol=1e-6)

    # tracing would hardcode the batch size
    def test_network_reading_batch_size_plays_untraced(self):
        network = BatchMean()
        vectors = torch.randn(3, GAME_VECTOR_LENGTH)
        values, _ = playable("batch mean", export(network))(vectors)
        torch.testing.assert_close(values, network(vectors)[0])


# a tiny run that still warms up, trains, crosses a stage and decays its LR
TINY = [replace(END, games=12, sims=10), replace(FULL, games=6, sims=10)]


def weights(folder):
    return torch.load(os.path.join(folder, "final.pt"), weights_only=False)["model_state_dict"]


@patch.multiple("ai.train", BATCH=8, WARMUP=8, PHASE=16)
class TrainTests(unittest.TestCase):
    def assertSameNetwork(self, first, second):
        for name, tensor in weights(first).items():
            self.assertTrue(torch.equal(tensor, weights(second)[name]), name)

    def assertExportPlaysLikeWeights(self, folder):
        network = AlphaTiger()
        network.load_state_dict(weights(folder))
        with open(os.path.join(folder, "final.pt2"), "rb") as file:
            pt2 = file.read()
        start = stage_full_game()
        jobs = [(start, (Player("final", 10),), seed, 8) for seed in range(4)]
        with pool(1) as workers:
            results = run(workers, {"final": pt2}, jobs)
        for seed, (winner, replay, _) in enumerate(results):
            self.assertEqual((winner, replay), play(start, (Player(network, 10),), seed, 8)[:2])

    def test_seed_repeats_training(self):
        with tempfile.TemporaryDirectory() as first, tempfile.TemporaryDirectory() as second:
            train(first, 3, TINY, workers=1)
            train(second, 3, TINY, workers=1)
            self.assertSameNetwork(first, second)
            self.assertExportPlaysLikeWeights(first)

    def test_continue_repeats_training(self):
        with tempfile.TemporaryDirectory() as whole, tempfile.TemporaryDirectory() as parts:
            train(whole, 3, TINY, workers=1)
            # a past deadline hands off after every phase
            train(parts, 3, TINY, workers=1, deadline=0)
            handoff = os.path.join(parts, "handoff.pt")
            handoffs = 0
            while os.path.exists(handoff):
                continue_from(handoff, workers=1, deadline=0)
                handoffs += 1
            self.assertGreater(handoffs, 1)
            self.assertSameNetwork(whole, parts)

    def test_recorded_curricula_give_recorded_buffer_and_simturns(self):
        with open("ai/models/manifest.json") as file:
            manifest = json.load(file)
        # the runs trained at TRAIN_RATIO 8 and LR 1e-3
        for name in ("v21beta", "v22beta", "v23beta"):
            curriculum = from_manifest(name)
            self.assertEqual(buffer_size(curriculum), manifest[name]["replay_buffer"], name)
            self.assertEqual(simturns(curriculum), manifest[name]["simturns"], name)


if __name__ == "__main__":
    unittest.main()
