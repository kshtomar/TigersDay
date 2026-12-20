// game/engine.py in C. Each NumPy expression becomes a loop that writes its slice of the mask.
#include <string.h>
#include "game.h"

void get_legal_moves(const State *state, bool *mask) {
    bool legal_dest[NODES];
    for (int n = 0; n < NODES; n++) legal_dest[n] = empty(state, n) || forts(state, n);
    if (is_battle(state)) legal_dest[state->defender] = false;

    // Moves of other phases stay False
    memset(mask, 0, MOVE_VECTOR_LENGTH);

    if (state->to_move == BRITISH_ARMY) {
        bool *legal_moves = mask + MOVE, *tire_in_place = mask + TIRE;
        for (int e = 0; e < EDGES; e++)
            legal_moves[e] = fresh_armies(state, EDGE_SOURCES[e]) && legal_dest[EDGE_DESTS[e]];
        for (int n = 0; n < NODES; n++) tire_in_place[n] = fresh_armies(state, n);
    }

    if (state->to_move == MYSORE_CARD) {
        bool *sepoy_mutiny = mask + SEPOY_MUTINY, *french_alliance = mask + FRENCH_ALLIANCE;
        bool *monsoon = mask + MONSOON, *cavalry_raid = mask + CAVALRY_RAID, *sea_trade = mask + SEA_TRADE;
        bool *mysore_power = mask + MYSORE_POWER, *mysore_pass = mask + PASS_MYSORE;
        bool *mysore3draw = mask + DRAW_IRON_ROCKETS, *mysore21draw = mask + DRAW_SEPOY_MUTINY;
        bool *mysore22draw = mask + DRAW_FRENCH_ALLIANCE;

        for (int n = 0; n < NODES; n++)
            sepoy_mutiny[n] = mysore_cards(state)[1] && (fresh_armies(state, n) || tired_armies(state, n)) && !KEYS[n];

        // np.any(ADJACENCY_MATRIX[forts], axis=0), from the edges the matrix is built from
        bool fort_neighbors[NODES] = {false};
        for (int e = 0; e < EDGES; e++) fort_neighbors[EDGE_DESTS[e]] |= forts(state, EDGE_SOURCES[e]);
        for (int n = 0; n < NODES; n++) french_alliance[n] = mysore_cards(state)[2] && fort_neighbors[n] && empty(state, n);

        for (int n = 0; n < NODES; n++) monsoon[n] = mysore_cards(state)[3] && fresh_armies(state, n);

        *cavalry_raid = mysore_cards(state)[4];

        for (int n = 0; n < NODES; n++)
            for (int c = 0; c < COASTS; c++)
                sea_trade[n * COASTS + c] = mysore_cards(state)[5] && empty(state, n) && forts(state, COASTAL_INDICES[c]);

        for (int k = 0; k < CARDS; k++) mysore_power[k] = mysore_cards(state)[k] && is_battle(state);

        for (int k = 1; k < CARDS; k++) mysore3draw[k] = mysore_cards(state)[0] && !mysore_cards(state)[k];
        for (int k = 3; k < CARDS; k++) mysore21draw[k] = mysore_cards(state)[1] && !mysore_cards(state)[k];
        for (int k = 3; k < CARDS; k++) mysore22draw[k] = mysore_cards(state)[2] && !mysore_cards(state)[k];

        *mysore_pass = true;
    }

    if (state->to_move == BRITISH_CARD) {
        bool *highlanders = mask + HIGHLANDERS, *royal_navy = mask + ROYAL_NAVY;
        bool *divide_and_rule = mask + DIVIDE_AND_RULE, *force_march = mask + FORCE_MARCH;
        bool *princely_states = mask + PRINCELY_STATES, *british_power = mask + BRITISH_POWER;
        bool *british3draw = mask + DRAW_WALL_BREACH, *british21draw = mask + DRAW_HIGHLANDERS;
        bool *british22draw = mask + DRAW_ROYAL_NAVY, *british_pass = mask + PASS_BRITISH;

        for (int n = 0; n < NODES; n++) highlanders[n] = british_cards(state)[1] && empty(state, n) && COASTAL[n];

        for (int n = 0; n < NODES; n++)
            for (int c = 0; c < COASTS; c++)
                royal_navy[n * COASTS + c] = british_cards(state)[2] && (fresh_armies(state, n) || tired_armies(state, n))
                                             && legal_dest[COASTAL_INDICES[c]];

        for (int e = 0; e < EDGES; e++)
            divide_and_rule[e] = british_cards(state)[3] && forts(state, EDGE_SOURCES[e]) && !KEYS[EDGE_SOURCES[e]]
                                 && empty(state, EDGE_DESTS[e]);

        for (int e = 0; e < EDGES; e++)
            force_march[e] = british_cards(state)[4] && tired_armies(state, EDGE_SOURCES[e]) && legal_dest[EDGE_DESTS[e]];

        for (int n = 0; n < NODES; n++) princely_states[n] = british_cards(state)[5] && empty(state, n) && KEYS[n];

        for (int k = 0; k < CARDS; k++) british_power[k] = british_cards(state)[k] && is_battle(state);

        for (int k = 1; k < CARDS; k++) british3draw[k] = british_cards(state)[0] && !british_cards(state)[k];
        for (int k = 3; k < CARDS; k++) british21draw[k] = british_cards(state)[1] && !british_cards(state)[k];
        for (int k = 3; k < CARDS; k++) british22draw[k] = british_cards(state)[2] && !british_cards(state)[k];

        *british_pass = true;
    }
}
