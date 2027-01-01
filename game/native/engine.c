// game/engine.py in C. Each NumPy expression becomes a loop that adds its legal moves to the list.
#include <string.h>
#include "game.h"

long list_legal_moves(const State *state, long *moves) {
    long count = 0;
    bool legal_dest[NODES];
    for (int n = 0; n < NODES; n++) legal_dest[n] = empty(state, n) || forts(state, n);
    if (is_battle(state)) legal_dest[state->defender] = false;

    if (state->to_move == BRITISH_MOVE) {
        for (int e = 0; e < EDGES; e++)
            if (fresh_armies(state, EDGE_SOURCES[e]) && legal_dest[EDGE_DESTS[e]]) moves[count++] = MOVE + e;
        for (int n = 0; n < NODES; n++)
            if (fresh_armies(state, n)) moves[count++] = TIRE + n;
    }

    if (state->to_move == MYSORE_CARD) {
        const bool *cards = mysore_cards(state);

        if (cards[1])
            for (int n = 0; n < NODES; n++)
                if ((fresh_armies(state, n) || tired_armies(state, n)) && !KEYS[n]) moves[count++] = SEPOY_MUTINY + n;

        if (cards[2]) {
            // np.any(ADJACENCY_MATRIX[forts], axis=0), from the edges the matrix is built from
            bool fort_neighbors[NODES] = {false};
            for (int e = 0; e < EDGES; e++) fort_neighbors[EDGE_DESTS[e]] |= forts(state, EDGE_SOURCES[e]);
            for (int n = 0; n < NODES; n++)
                if (fort_neighbors[n] && empty(state, n)) moves[count++] = FRENCH_ALLIANCE + n;
        }

        if (cards[3])
            for (int n = 0; n < NODES; n++)
                if (fresh_armies(state, n)) moves[count++] = MONSOON + n;

        if (cards[4]) moves[count++] = CAVALRY_RAID;

        if (cards[5])
            for (int n = 0; n < NODES; n++)
                if (empty(state, n))
                    for (int c = 0; c < COASTS; c++)
                        if (forts(state, COASTAL_INDICES[c])) moves[count++] = SEA_TRADE + n * COASTS + c;

        if (is_battle(state))
            for (int k = 0; k < CARDS; k++)
                if (cards[k]) moves[count++] = MYSORE_POWER + k;

        for (int k = 1; k < CARDS; k++)
            if (cards[0] && !cards[k]) moves[count++] = DRAW_IRON_ROCKETS + k;
        for (int k = 3; k < CARDS; k++)
            if (cards[1] && !cards[k]) moves[count++] = DRAW_SEPOY_MUTINY + k;
        for (int k = 3; k < CARDS; k++)
            if (cards[2] && !cards[k]) moves[count++] = DRAW_FRENCH_ALLIANCE + k;

        moves[count++] = PASS_MYSORE;
    }

    if (state->to_move == BRITISH_CARD) {
        const bool *cards = british_cards(state);

        if (cards[1])
            for (int n = 0; n < NODES; n++)
                if (empty(state, n) && COASTAL[n]) moves[count++] = HIGHLANDERS + n;

        if (cards[2])
            for (int n = 0; n < NODES; n++)
                if (fresh_armies(state, n) || tired_armies(state, n))
                    for (int c = 0; c < COASTS; c++)
                        if (legal_dest[COASTAL_INDICES[c]]) moves[count++] = ROYAL_NAVY + n * COASTS + c;

        if (cards[3])
            for (int e = 0; e < EDGES; e++) {
                long src = EDGE_SOURCES[e], dest = EDGE_DESTS[e];
                if (forts(state, src) && !KEYS[src] && empty(state, dest)) moves[count++] = DIVIDE_AND_RULE + e;
            }

        if (cards[4])
            for (int e = 0; e < EDGES; e++)
                if (tired_armies(state, EDGE_SOURCES[e]) && legal_dest[EDGE_DESTS[e]]) moves[count++] = FORCE_MARCH + e;

        if (cards[5])
            for (int n = 0; n < NODES; n++)
                if (empty(state, n) && KEYS[n]) moves[count++] = PRINCELY_STATES + n;

        if (is_battle(state))
            for (int k = 0; k < CARDS; k++)
                if (cards[k]) moves[count++] = BRITISH_POWER + k;

        for (int k = 1; k < CARDS; k++)
            if (cards[0] && !cards[k]) moves[count++] = DRAW_WALL_BREACH + k;
        for (int k = 3; k < CARDS; k++)
            if (cards[1] && !cards[k]) moves[count++] = DRAW_HIGHLANDERS + k;
        for (int k = 3; k < CARDS; k++)
            if (cards[2] && !cards[k]) moves[count++] = DRAW_ROYAL_NAVY + k;

        moves[count++] = PASS_BRITISH;
    }
    return count;
}

void get_legal_moves(const State *state, bool *mask) {
    long moves[MOVE_VECTOR_LENGTH];
    long count = list_legal_moves(state, moves);
    // Moves of other phases stay False
    memset(mask, 0, MOVE_VECTOR_LENGTH);
    for (int i = 0; i < count; i++) mask[moves[i]] = true;
}
