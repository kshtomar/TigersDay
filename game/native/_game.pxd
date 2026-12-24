cdef extern from "game.h":
    # C bool is one byte, like NumPy's bool
    ctypedef unsigned char bool
    enum: GAME_VECTOR_LENGTH, MOVE_VECTOR_LENGTH, CARDS, NO_UNIT

    ctypedef struct State:
        bool vector[GAME_VECTOR_LENGTH]
        int attacker, defender, card_strength, to_move, turn, bluck, mluck

    void init_state(State *state)
    void default_setup(State *state)
    void set_node_fresh_army(State *state, long node)
    void set_node_tired_army(State *state, long node)
    void set_node_fort(State *state, long node)
    void set_node_empty(State *state, long node)
    void clear_battle(State *state)
    void set_to_move(State *state, long to_move_idx)
    void set_turn(State *state, long turn_number)
    void set_attacker(State *state, long value)
    void set_defender(State *state, long value)
    void set_card_strength(State *state, long value)
    void turn_refresh(State *state)

    long c_list_legal_moves "list_legal_moves"(const State *state, long *moves)
    void c_get_legal_moves "get_legal_moves"(const State *state, bool *mask)
    void c_get_next_state "get_next_state"(const State *state, long move, State *next_state)
    long c_get_state_winner "get_state_winner"(const State *state)
    bool c_is_battle_won "is_battle_won"(const State *state, long defender, long net_card_strength)
    void c_resolve_battles "resolve_battles"(State *state, long attacker, long defender, long net_card_strength)
    long c_get_luck_outcomes "get_luck_outcomes"(const State *state, State *outcomes)


cdef class GameState:
    cdef State s
    cpdef GameState copy(self)


cpdef GameState copy_from(object state)
cpdef list list_legal_moves(GameState state)
cpdef get_legal_moves(GameState state)
cpdef GameState get_next_state(GameState state, long move)
cpdef long get_state_winner(GameState state)
cpdef bint is_battle_won(GameState state, long defender, long net_card_strength)
cpdef GameState resolve_battles(GameState state, long attacker, long defender, long net_card_strength)
cpdef list get_luck_outcomes(GameState state)
