import random
from dataclasses import dataclass

from game.constants import *
from game.state import GameState


def stage_full_game() -> GameState:
    """Default setup position."""
    state = GameState()
    state.default_setup()
    return state


# proposed by Singh & Tomar, December 2026
def stage_blend_game(chance) -> GameState:
    state = stage_full_game()
    changes = state.set_node_empty, state.set_node_fort, state.set_node_tired_army, state.set_node_fresh_army
    for node in range(NODES):
        if random.random() < chance:
            random.choice(changes)(node)
    if random.random() < chance:
        state.turn = random.randint(1, TURNS)
    if random.random() < chance:
        state.to_move = random.randrange(len(WHO_TO_MOVE))
    for hand in state.mysore_cards, state.british_cards:
        for card in range(CARDS):
            if random.random() < chance:
                hand[card] = random.random() < 0.5
    return state


@dataclass
class Stage:
    chance: float
    games: int
    sims: int
    # game turns from the stage's start to the end of the game
    turns: float

    def start(self, game) -> GameState:
        return stage_blend_game(self.chance * (1 - game / self.games))


BLEND = Stage(1, 40_000, 100, 3.25)
# no chance of randomizing
FULL = Stage(0, 250_000, 100, 4)
CURRICULUM = [BLEND, FULL]
