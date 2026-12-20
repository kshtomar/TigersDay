// game/updater.py in C. States are mutated in place where the Python reassigns the same object.
#include "game.h"

// The MOVE_SPACE segment a move falls in, and its index there
#define IN(name) (move >= name && move < name + name##_SIZE && ((idx = move - name), 1))

void get_next_state(const State *state, long move, State *next_state) {
    long idx;
    *next_state = *state;

    // node
    if (IN(TIRE)) {
        set_node_tired_army(next_state, idx);
    } else if (IN(SEPOY_MUTINY)) {
        mysore_cards(next_state)[1] = false;
        if (state->attacker == idx) clear_battle(next_state);
        set_node_empty(next_state, idx);
    } else if (IN(FRENCH_ALLIANCE)) {
        mysore_cards(next_state)[2] = false;
        set_node_fort(next_state, idx);
    } else if (IN(MONSOON)) {
        mysore_cards(next_state)[3] = false;
        set_node_tired_army(next_state, idx);
    } else if (IN(HIGHLANDERS)) {
        british_cards(next_state)[1] = false;
        set_node_fresh_army(next_state, idx);
    } else if (IN(PRINCELY_STATES)) {
        british_cards(next_state)[5] = false;
        set_node_tired_army(next_state, idx);
    }
    // edge
    else if (IN(MOVE) || IN(DIVIDE_AND_RULE) || IN(FORCE_MARCH)) {
        long src = EDGE_SOURCES[idx], dest = EDGE_DESTS[idx];
        bool is_fort_defending = forts(state, dest);
        if (IN(MOVE)) {
            if (is_fort_defending) {
                set_node_tired_army(next_state, src);
                set_attacker(next_state, src);
                set_defender(next_state, dest);
                set_card_strength(next_state, 0);
            } else {
                set_node_empty(next_state, src);
                set_node_tired_army(next_state, dest);
            }
        } else if (IN(DIVIDE_AND_RULE)) {
            british_cards(next_state)[3] = false;
            if (state->defender == src) {
                set_node_tired_army(next_state, src);
                set_node_empty(next_state, state->attacker);
                clear_battle(next_state);
            } else {
                set_node_empty(next_state, src);
            }
            set_node_fort(next_state, dest);
        } else {
            british_cards(next_state)[4] = false;
            if (state->attacker == src) clear_battle(next_state);
            if (is_fort_defending) {
                resolve_battles(next_state, src, dest, -state->card_strength);
            } else {
                set_node_empty(next_state, src);
                set_node_tired_army(next_state, dest);
            }
        }
    }
    // bcard
    else if (IN(BRITISH_POWER)) {
        british_cards(next_state)[idx] = false;
        resolve_battles(next_state, NO_UNIT, NO_UNIT, CARD_VALUE[idx] - state->card_strength);
    } else if (IN(DRAW_WALL_BREACH)) {
        british_cards(next_state)[0] = false;
        british_cards(next_state)[idx] = true;
    } else if (IN(DRAW_HIGHLANDERS)) {
        british_cards(next_state)[1] = false;
        british_cards(next_state)[idx] = true;
    } else if (IN(DRAW_ROYAL_NAVY)) {
        british_cards(next_state)[2] = false;
        british_cards(next_state)[idx] = true;
    }
    // mcard
    else if (IN(MYSORE_POWER)) {
        mysore_cards(next_state)[idx] = false;
        set_card_strength(next_state, CARD_VALUE[idx]);
    } else if (IN(DRAW_IRON_ROCKETS)) {
        mysore_cards(next_state)[0] = false;
        mysore_cards(next_state)[idx] = true;
    } else if (IN(DRAW_SEPOY_MUTINY)) {
        mysore_cards(next_state)[1] = false;
        mysore_cards(next_state)[idx] = true;
    } else if (IN(DRAW_FRENCH_ALLIANCE)) {
        mysore_cards(next_state)[2] = false;
        mysore_cards(next_state)[idx] = true;
    }
    // blank; passing changes nothing
    else if (IN(CAVALRY_RAID)) {
        mysore_cards(next_state)[4] = false;
        next_state->bluck += 1;
    }
    // coastal
    else if (IN(SEA_TRADE) || IN(ROYAL_NAVY)) {
        long node = idx / COASTS, coast = COASTAL_INDICES[idx % COASTS];
        if (IN(SEA_TRADE)) {
            mysore_cards(next_state)[5] = false;
            if (state->defender == coast) {
                set_node_tired_army(next_state, coast);
                set_node_empty(next_state, state->attacker);
                clear_battle(next_state);
            } else {
                set_node_empty(next_state, coast);
            }
            set_node_fort(next_state, node);
        } else {
            british_cards(next_state)[2] = false;
            if (state->attacker == node) clear_battle(next_state);
            bool is_fort_defending = forts(state, coast);
            if (is_fort_defending) {
                resolve_battles(next_state, node, coast, -state->card_strength);
            } else {
                bool is_fresh = fresh_armies(state, node);
                set_node_empty(next_state, node);
                if (is_fresh)
                    set_node_fresh_army(next_state, coast);
                else
                    set_node_tired_army(next_state, coast);
            }
        }
    }

    if (state->to_move == BRITISH_CARD) {
        resolve_battles(next_state, NO_UNIT, NO_UNIT, -state->card_strength);
        if (state->turn != 4 && !any_fresh_armies(next_state)) turn_refresh(next_state);
    }
    set_to_move(next_state, next_state->to_move + 1);
}

long get_state_winner(const State *state) {
    // 1 for British win, -1 for Mysore win, 0 for game in progress
    long keys_held = 0;
    for (int n = 0; n < NODES; n++) keys_held += (tired_armies(state, n) || fresh_armies(state, n)) && KEYS[n];
    if (keys_held == 5) return BRITISH_WIN;
    // turn_refresh leaves British without fresh armies only when they have no armies
    else if (!any_fresh_armies(state) && state->to_move == BRITISH_ARMY) return MYSORE_WIN;
    else return 0;
}

bool is_battle_won(const State *state, long defender, long net_card_strength) {
    const bool *adjacent_mask = ADJACENCY_MATRIX[defender];
    long attacker_strength = 0, defender_strength = 0;
    for (int n = 0; n < NODES; n++) {
        attacker_strength += (fresh_armies(state, n) || tired_armies(state, n)) && adjacent_mask[n];
        defender_strength += forts(state, n) && adjacent_mask[n];
    }
    return attacker_strength + net_card_strength > defender_strength;
}

void resolve_battles(State *state, long attacker, long defender, long net_card_strength) {
    bool battle1 = false, battle2 = false;
    // first battle from state, second battle from parameters
    if (state->attacker != NO_UNIT) {
        battle1 = is_battle_won(state, state->defender, net_card_strength);
        if (battle1)
            state->mluck += 1;
        else
            state->bluck += 1;
    }
    if (attacker != NO_UNIT) {
        battle2 = is_battle_won(state, defender, 0);
        if (battle2)
            state->mluck += 1;
        else
            state->bluck += 1;
    }
    // preserve fresh/tired state of attacker
    if (battle1) {
        set_node_tired_army(state, state->defender);
        set_node_empty(state, state->attacker);
    }
    if (battle2) {
        bool is_fresh = fresh_armies(state, attacker);
        set_node_empty(state, attacker);
        if (is_fresh)
            set_node_fresh_army(state, defender);
        else
            set_node_tired_army(state, defender);
    }
    clear_battle(state);
}

long get_luck_outcomes(const State *state, State *outcomes) {
    long count = 0;
    if (state->bluck) {
        for (int i = 0; i < CARDS; i++) {
            if (british_cards(state)[i]) {
                State *luck_state = &outcomes[count++];
                *luck_state = *state;
                british_cards(luck_state)[i] = false;
                luck_state->bluck -= 1;
            }
        }
        if (!count) {
            outcomes[0] = *state;
            outcomes[0].bluck -= 1;
            return 1;
        }
        return count;
    }

    if (state->mluck) {
        for (int i = 0; i < CARDS; i++) {
            if (mysore_cards(state)[i]) {
                State *luck_state = &outcomes[count++];
                *luck_state = *state;
                mysore_cards(luck_state)[i] = false;
                luck_state->mluck -= 1;
            }
        }
        if (!count) {
            outcomes[0] = *state;
            outcomes[0].mluck -= 1;
            return 1;
        }
        return count;
    }
    // no luck outcomes
    outcomes[0] = *state;
    return 1;
}
