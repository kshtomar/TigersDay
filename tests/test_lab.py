import unittest
from unittest.mock import patch

from ai.batch import pool
from ai.neural import AlphaTiger, load_checkpoint
from lab.match import match


def released(name):
    network = AlphaTiger()
    load_checkpoint(network, None, f"ai/models/pt/{name}.pt")
    return network


@patch("lab.match.SIMULATIONS", 10)
class MatchTests(unittest.TestCase):
    def test_swapped_match_complements(self):
        first, second = released("v21beta"), released("v22beta")
        with pool(2) as workers:
            rows = match(workers, first, second, 8)
            swapped = match(workers, second, first, 8)
        # faction alone must not decide every game
        self.assertNotEqual(rows, swapped)
        for row, other in zip(rows, swapped, strict=True):
            # same two games, sides swapped
            self.assertEqual(row, [not won for won in reversed(other)])


if __name__ == "__main__":
    unittest.main()
