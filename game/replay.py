import game.updater as Updater
from game.state import GameState
from game.constants import *

def states(replay_log, start = None):
    # accept any starting position as game string
    if start:
        state = GameState().read_str(start)
    else:
        state = GameState()
        state.default_setup()
    yield state

    for move in replay_log:
        if state.is_luck:
            state = Updater.get_luck_outcomes(state)[move]
        else:
            state = Updater.get_next_state(state, move)
        yield state

def notate(replay_log, start = None):
    history = list(states(replay_log, start))
    algebraic = ""

    for before, move, after in zip(history, replay_log, history[1:]):
        if not before.is_luck:
            algebraic += notate_move(before, move) + " "
        else:
            changed = np.flatnonzero(before.vector != after.vector)
            if len(changed):
                index = changed[0]
                if index >= CARDS:
                    algebraic += CARDS_ABBREV[MYSORE_CARDS[index - CARDS]] + " "
                else:
                    algebraic += CARDS_ABBREV[BRITISH_CARDS[index]] + " "

        if after.turn != before.turn:
            algebraic += "+ "

    algebraic += "# "
    if Updater.get_state_winner(history[-1]) == BRITISH_WIN:
        algebraic += "1-0"
    else:
        algebraic += "0-1"

    return algebraic

def notate_move(state, move):
    offset = 0
    gap = ">"
    move_string = ""
    for name, size, move_type in MOVE_SPACE:
        if offset <= move < offset + size:
            idx = move - offset
            if name in CARDS_ABBREV:
                move_string += CARDS_ABBREV[name] + ":"
            if move_type == "node":
                move_string += NODES_ABBREV[idx]
                return move_string
            elif move_type == "edge":
                if state.forts[int(EDGE_DESTS[idx])]:
                    if name == "Move" or name == "Force March":
                        gap = "x"
                src_name = NODES_ABBREV[int(EDGE_SOURCES[idx])] 
                dest_name = NODES_ABBREV[int(EDGE_DESTS[idx])] 
                return move_string + src_name + gap + dest_name
            elif move_type == "bcard":
                if name == "British Power":
                    move_string += CARDS_ABBREV[BRITISH_CARDS[idx]] + ":"
                    card_name = "x"
                else:
                    card_name = CARDS_ABBREV[BRITISH_CARDS[idx]]
                return move_string + card_name
            elif move_type == "mcard":
                if name == "Mysore Power":
                    move_string += CARDS_ABBREV[MYSORE_CARDS[idx]] + ":"
                    card_name = "x"
                else:
                    card_name = CARDS_ABBREV[MYSORE_CARDS[idx]]
                return move_string + card_name
            elif move_type == "blank":
                if name == "Cavalry Raid":
                    return move_string
                else:
                    return "pass"
            elif move_type == "coastal":
                node = NODES_ABBREV[idx // len(COASTAL_INDICES)]
                coast = NODES_ABBREV[int(COASTAL_INDICES[idx % len(COASTAL_INDICES)])]
                if name == "Royal Navy":
                    if state.forts[int(COASTAL_INDICES[idx % len(COASTAL_INDICES)])]:
                        gap = "x"
                    return move_string + node + gap + coast
                elif name == "Sea Trade":
                    return move_string + coast + gap + node
        offset += size
    return "none"
