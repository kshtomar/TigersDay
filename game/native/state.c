// game/state.py in C. Copying a state is struct assignment.
#include <string.h>
#include "game.h"

void init_state(State *state) {
    memset(state->vector, 0, GAME_VECTOR_LENGTH);
    // store as integer behind the scenes, one hot for the AI, -1 is blank
    state->attacker = NO_UNIT;
    state->defender = NO_UNIT;
    set_card_strength(state, 0);
    set_to_move(state, BRITISH_ARMY);
    set_turn(state, 1);
    state->bluck = 0;
    state->mluck = 0;
    for (int i = 0; i < CARDS; i++) mysore_cards(state)[i] = true;
    for (int i = 0; i < CARDS; i++) british_cards(state)[i] = true;
}

void default_setup(State *state) {
    set_node_fresh_army(state, NODE_BOMBAY);
    set_node_fresh_army(state, NODE_HYDERABAD);
    set_node_fresh_army(state, NODE_MADRAS);
    set_node_fresh_army(state, NODE_TRAVANCORE);

    set_node_fort(state, NODE_DARWAR);
    set_node_fort(state, NODE_CHITALDOORG);
    set_node_fort(state, NODE_MANGALORE);
    set_node_fort(state, NODE_BANGALORE);
    set_node_fort(state, NODE_SERINGAPATAM);
    set_node_fort(state, NODE_ERODE);
    set_node_fort(state, NODE_COIMBATORE);
    set_node_fort(state, NODE_MAHE);
    set_node_fort(state, NODE_DINDIGUL);

    set_turn(state, 1);
    set_to_move(state, BRITISH_ARMY);
}

void set_node_fresh_army(State *state, long node) {
    set_node_empty(state, node);
    state->vector[IDX_NODES_OFFSET + 3 * node] = true;
}

void set_node_tired_army(State *state, long node) {
    set_node_empty(state, node);
    state->vector[IDX_NODES_OFFSET + 3 * node + 1] = true;
}

void set_node_fort(State *state, long node) {
    set_node_empty(state, node);
    state->vector[IDX_NODES_OFFSET + 3 * node + 2] = true;
}

void set_node_empty(State *state, long node) {
    long start_idx = IDX_NODES_OFFSET + 3 * node;
    memset(state->vector + start_idx, 0, 3);
}

void clear_battle(State *state) {
    set_attacker(state, NO_UNIT);
    set_defender(state, NO_UNIT);
    set_card_strength(state, 0);
}

void set_to_move(State *state, long to_move_idx) {
    state->to_move = to_move_idx % 3;
    memset(state->vector + IDX_WHO_TO_MOVE_OFFSET, 0, IDX_WHO_TO_MOVE_SIZE);
    state->vector[IDX_WHO_TO_MOVE_OFFSET + to_move_idx % 3] = true;
}

void set_turn(State *state, long turn_number) {
    state->turn = turn_number;
    memset(state->vector + IDX_TURN_OFFSET, 0, IDX_TURN_SIZE);
    state->vector[IDX_TURN_OFFSET + (turn_number - 1)] = true;
}

void set_attacker(State *state, long value) {
    state->attacker = value;
    memset(state->vector + IDX_ATTACKER_OFFSET, 0, IDX_ATTACKER_SIZE);
    if (value != NO_UNIT) state->vector[IDX_ATTACKER_OFFSET + value] = true;
}

void set_defender(State *state, long value) {
    state->defender = value;
    memset(state->vector + IDX_DEFENDER_OFFSET, 0, IDX_DEFENDER_SIZE);
    if (value != NO_UNIT) state->vector[IDX_DEFENDER_OFFSET + value] = true;
}

void set_card_strength(State *state, long value) {
    state->card_strength = value;
    memset(state->vector + IDX_COMBAT_STRENGTH_OFFSET, 0, IDX_COMBAT_STRENGTH_SIZE);
    state->vector[IDX_COMBAT_STRENGTH_OFFSET + value] = true;
}

void turn_refresh(State *state) {
    set_turn(state, state->turn + 1);
    for (int n = 0; n < NODES; n++) {
        state->vector[IDX_NODES_OFFSET + 3 * n] = tired_armies(state, n);
        state->vector[IDX_NODES_OFFSET + 3 * n + 1] = false;
    }
    for (int i = 0; i < CARDS; i++) mysore_cards(state)[i] = true;
    for (int i = 0; i < CARDS; i++) british_cards(state)[i] = true;
    state->bluck = 0;
    state->mluck = 0;
}
