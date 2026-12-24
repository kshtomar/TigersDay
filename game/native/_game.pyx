# cython: language_level=3
"""game.state, game.engine and game.updater over their C port in game.h."""
cimport numpy as cnp
import numpy as np
import game.state

cnp.import_array()

Reference = game.state.GameState


cdef class GameState:
    IDX_BRITISH_CARDS_OFFSET = Reference.IDX_BRITISH_CARDS_OFFSET
    IDX_MYSORE_CARDS_OFFSET = Reference.IDX_MYSORE_CARDS_OFFSET
    IDX_NODES_OFFSET = Reference.IDX_NODES_OFFSET
    IDX_TURN_OFFSET = Reference.IDX_TURN_OFFSET
    IDX_WHO_TO_MOVE_OFFSET = Reference.IDX_WHO_TO_MOVE_OFFSET
    IDX_COMBAT_STRENGTH_OFFSET = Reference.IDX_COMBAT_STRENGTH_OFFSET
    IDX_ATTACKER_OFFSET = Reference.IDX_ATTACKER_OFFSET
    IDX_DEFENDER_OFFSET = Reference.IDX_DEFENDER_OFFSET
    IDX_BRITISH_CARDS = Reference.IDX_BRITISH_CARDS
    IDX_MYSORE_CARDS = Reference.IDX_MYSORE_CARDS
    IDX_TURN = Reference.IDX_TURN
    IDX_WHO_TO_MOVE = Reference.IDX_WHO_TO_MOVE
    IDX_COMBAT_STRENGTH = Reference.IDX_COMBAT_STRENGTH
    IDX_ATTACKER = Reference.IDX_ATTACKER
    IDX_DEFENDER = Reference.IDX_DEFENDER

    def __init__(self):
        init_state(&self.s)

    @property
    def vector(self):
        # A view of the struct's bits; it keeps this state alive
        cdef cnp.npy_intp length = GAME_VECTOR_LENGTH
        cdef cnp.ndarray view = cnp.PyArray_SimpleNewFromData(1, &length, cnp.NPY_BOOL, <void *>self.s.vector)
        cnp.set_array_base(view, self)
        return view

    @vector.setter
    def vector(self, value):
        self.vector[:] = value

    # Raw fields, as game.state.GameState stores them
    @property
    def _attacker(self):
        return self.s.attacker

    @_attacker.setter
    def _attacker(self, long value):
        self.s.attacker = value

    @property
    def _defender(self):
        return self.s.defender

    @_defender.setter
    def _defender(self, long value):
        self.s.defender = value

    @property
    def _card_strength(self):
        return self.s.card_strength

    @_card_strength.setter
    def _card_strength(self, long value):
        self.s.card_strength = value

    @property
    def _to_move(self):
        return self.s.to_move

    @_to_move.setter
    def _to_move(self, long value):
        self.s.to_move = value

    @property
    def _turn(self):
        return self.s.turn

    @_turn.setter
    def _turn(self, long value):
        self.s.turn = value

    @property
    def bluck(self):
        return self.s.bluck

    @bluck.setter
    def bluck(self, long value):
        self.s.bluck = value

    @property
    def mluck(self):
        return self.s.mluck

    @mluck.setter
    def mluck(self, long value):
        self.s.mluck = value

    def default_setup(self):
        default_setup(&self.s)

    cpdef GameState copy(self):
        cdef GameState new_state = GameState.__new__(GameState)
        new_state.s = self.s
        return new_state

    def set_node_fresh_army(self, long node):
        set_node_fresh_army(&self.s, node)

    def set_node_tired_army(self, long node):
        set_node_tired_army(&self.s, node)

    def set_node_fort(self, long node):
        set_node_fort(&self.s, node)

    def set_node_empty(self, long node):
        set_node_empty(&self.s, node)

    def clear_battle(self):
        clear_battle(&self.s)

    @property
    def fresh_armies(self):
        return self.vector[self.IDX_NODES_OFFSET : self.IDX_TURN_OFFSET : 3]

    @property
    def tired_armies(self):
        return self.vector[self.IDX_NODES_OFFSET + 1 : self.IDX_TURN_OFFSET : 3]

    @property
    def forts(self):
        return self.vector[self.IDX_NODES_OFFSET + 2 : self.IDX_TURN_OFFSET : 3]

    @property
    def empty(self):
        return ~(self.fresh_armies | self.tired_armies | self.forts)

    @property
    def mysore_cards(self):
        return self.vector[self.IDX_MYSORE_CARDS]

    @property
    def british_cards(self):
        return self.vector[self.IDX_BRITISH_CARDS]

    @property
    def to_move(self):
        return self.s.to_move

    @to_move.setter
    def to_move(self, long to_move_idx):
        set_to_move(&self.s, to_move_idx)

    @property
    def turn(self):
        return self.s.turn

    @turn.setter
    def turn(self, long turn_number):
        set_turn(&self.s, turn_number)

    @property
    def attacker(self):
        return self.s.attacker

    @attacker.setter
    def attacker(self, long value):
        set_attacker(&self.s, value)

    @property
    def defender(self):
        return self.s.defender

    @defender.setter
    def defender(self, long value):
        set_defender(&self.s, value)

    @property
    def card_strength(self):
        return self.s.card_strength

    @card_strength.setter
    def card_strength(self, long value):
        set_card_strength(&self.s, value)

    @property
    def is_battle(self):
        return self.s.attacker != NO_UNIT

    @property
    def is_luck(self):
        return self.s.bluck or self.s.mluck

    def turn_refresh(self):
        turn_refresh(&self.s)

    def __str__(self):
        return "".join("1" if bit else "0" for bit in self.vector)

    def read_str(self, bit_str):
        # The frontend's checks live in game.state
        return copy_from(Reference().read_str(bit_str))


cpdef GameState copy_from(object state):
    cdef GameState new_state = GameState.__new__(GameState)
    new_state.vector = state.vector
    new_state.s.attacker = state._attacker
    new_state.s.defender = state._defender
    new_state.s.card_strength = state._card_strength
    new_state.s.to_move = state._to_move
    new_state.s.turn = state._turn
    new_state.s.bluck = state.bluck
    new_state.s.mluck = state.mluck
    return new_state


cpdef list list_legal_moves(GameState state):
    cdef long moves[MOVE_VECTOR_LENGTH]
    cdef long count = c_list_legal_moves(&state.s, moves)
    return [moves[i] for i in range(count)]


cpdef get_legal_moves(GameState state):
    cdef cnp.npy_intp length = MOVE_VECTOR_LENGTH
    cdef cnp.ndarray mask = cnp.PyArray_EMPTY(1, &length, cnp.NPY_BOOL, 0)
    c_get_legal_moves(&state.s, <bool *>cnp.PyArray_DATA(mask))
    return mask


cpdef GameState get_next_state(GameState state, long move):
    cdef GameState next_state = GameState.__new__(GameState)
    c_get_next_state(&state.s, move, &next_state.s)
    return next_state


cpdef long get_state_winner(GameState state):
    return c_get_state_winner(&state.s)


cpdef bint is_battle_won(GameState state, long defender, long net_card_strength):
    return c_is_battle_won(&state.s, defender, net_card_strength)


cpdef GameState resolve_battles(GameState state, long attacker, long defender, long net_card_strength):
    c_resolve_battles(&state.s, attacker, defender, net_card_strength)
    return state


cpdef list get_luck_outcomes(GameState state):
    cdef State outcomes[CARDS]
    cdef long count = c_get_luck_outcomes(&state.s, outcomes)
    cdef GameState luck_state
    result = []
    for i in range(count):
        luck_state = GameState.__new__(GameState)
        luck_state.s = outcomes[i]
        result.append(luck_state)
    return result
