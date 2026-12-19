import unittest
from pathlib import Path
from unittest.mock import patch

from ai.batch import pool
from lab.match import match


def released(name):
    return Path(f"ai/models/pt2/{name}.pt2").read_bytes()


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
