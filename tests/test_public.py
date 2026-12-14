import json
import subprocess
import unittest
from pathlib import Path

import numpy as np

from game.state import GameState
import game.engine as Engine
import game.updater as Updater
import game.replay as Replay


def record(game_count, rng):
    # Random games with each step's position, legal moves, move, notation and luck picks
    games = []
    for _ in range(game_count):
        state = GameState()
        state.default_setup()
        steps = []
        while True:
            winner = int(Updater.get_state_winner(state))
            mask = Engine.get_legal_moves(state)
            step = {"state": str(state), "winner": winner, "mask": "".join("1" if legal else "0" for legal in mask)}
            steps.append(step)
            if winner:
                break
            move = int(rng.choice(np.flatnonzero(mask)))
            step["move"] = move
            step["notation"] = Replay.notate_move(state, move)
            state = Updater.get_next_state(state, move)
            step["next"] = str(state)
            step["luck"] = []
            while state.is_luck:
                outcomes = Updater.get_luck_outcomes(state)
                pick = int(rng.integers(len(outcomes)))
                step["luck"].append([len(outcomes), pick])
                state = outcomes[pick]
        games.append(steps)
    return games


class PublicTests(unittest.TestCase):
    def test_browser_engine_matches_python(self):
        games = record(100, np.random.default_rng(17))
        replay = Path(__file__).with_suffix(".js")
        result = subprocess.run(["node", replay], input=json.dumps(games), capture_output=True, text=True, check=True)
        self.assertEqual(json.loads(result.stdout), [])


if __name__ == "__main__":
    unittest.main()
