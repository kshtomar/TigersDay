import random
from dataclasses import dataclass, replace
from typing import Callable

import numpy as np

import game.updater as Updater
import game.engine as Engine
from game.constants import *
from ai.neural import MANIFEST
from game.state import GameState


@dataclass
class Stage:
    start: Callable[[], GameState]
    # Set temperature to 0 after this many moves
    temperature_cutoff: int
    games: int
    sims: int
    # game turns from the stage's start to the end of the game
    turns: int


def stage_full_game() -> GameState:
    """Default setup position."""
    state = GameState()
    state.default_setup()
    return state

def stage_early_game() -> GameState:
    """Handmade position after the opening of the game."""
    state = GameState()
    state.default_setup()
    state.set_node_empty(random.randrange(NODES))
    state = perturb_state(state, 3)
    return state

def stage_mid_game() -> GameState:
    """Handmade position midway through the game."""
    state = GameState()
    for _ in range(random.randrange(5,7)):
        state.set_node_fresh_army(random.randrange(NODES))
    state.set_node_fort(NODE_TO_IDX["Seringapatam"])
    state.set_node_fort(NODE_TO_IDX["Coimbatore"])
    state.set_node_fort(NODE_TO_IDX["Erode"])
    state.set_node_fort(NODE_TO_IDX["Mahé"])
    for _ in range(random.randrange(2,5)):
        state.set_node_fort(random.randrange(NODES))
    state.set_node_fresh_army(random.randrange(NODES))
    state.turn = 2
    state = perturb_state(state, 3)
    return state

def stage_late_game() -> GameState:
    """Handmade position late in the game."""
    state = GameState()
    for _ in range(random.randrange(4,7)):
        state.set_node_fresh_army(random.randrange(NODES))
    state.set_node_fort(NODE_TO_IDX["Seringapatam"])
    state.set_node_fort(NODE_TO_IDX["Coimbatore"])
    for _ in range(random.randrange(2,5)):
        state.set_node_fort(random.randrange(NODES))
    state.set_node_fresh_army(random.randrange(NODES))
    state.turn = 3
    state = perturb_state(state, 3)
    return state

def stage_end_game() -> GameState:
    """Handmade position before the ending of the game."""
    state = GameState()
    for _ in range(random.randrange(6)):
        state.set_node_fort(random.randrange(NODES))
    for _ in range(random.randrange(6,8)):
        state.set_node_fresh_army(random.randrange(NODES))
    state.turn = 4
    state = perturb_state(state, 3)
    return state

def perturb_state(state, depth):
    for _ in range(depth):
        if Updater.get_state_winner(state) != 0:
            break

        legal_mask = Engine.get_legal_moves(state)
        state = Updater.get_next_state(state, np.random.choice(np.nonzero(legal_mask)[0]))
        while state.is_luck:
            outcomes = Updater.get_luck_outcomes(state)
            state = random.choice(outcomes)
    return state


END = Stage(stage_end_game, 3, 80_000, 100, 1)
LATE = Stage(stage_late_game, 6, 80_000, 100, 2)
MID = Stage(stage_mid_game, 9, 80_000, 100, 3)
EARLY = Stage(stage_early_game, 12, 80_000, 100, 4)
FULL = Stage(stage_full_game, 12, 80_000, 100, 4)
CURRICULUM = [END, LATE, MID, EARLY, FULL]
STAGES = {"end": END, "late": LATE, "mid": MID, "early": EARLY, "full": FULL}


def from_manifest(name):
    curriculum = []
    for record in MANIFEST[name]["curriculum"]:
        fields = {key: record[key] for key in ("games", "sims", "temperature_cutoff")}
        curriculum.append(replace(STAGES[record["stage"]], **fields))
    return curriculum
