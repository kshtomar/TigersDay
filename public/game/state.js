// Game state, ported from game/state.py
(function (global) {
  'use strict';

  const { NODE_TO_IDX, NODES, CARDS, TURNS, NO_UNIT, BRITISH_MOVE, WHO_TO_MOVE } = global.Constants;

  // Where each field starts in the vector the network reads; fields after the cards are one-hot
  const BRITISH_CARDS_AT = 0;
  const MYSORE_CARDS_AT = BRITISH_CARDS_AT + CARDS;
  // fresh army, tired army and fort for each node
  const UNITS_AT = MYSORE_CARDS_AT + CARDS;
  const TURN_AT = UNITS_AT + 3 * NODES;
  const TO_MOVE_AT = TURN_AT + TURNS;
  const STRENGTH_AT = TO_MOVE_AT + WHO_TO_MOVE.length;
  const ATTACKER_AT = STRENGTH_AT + 4;
  const DEFENDER_AT = ATTACKER_AT + NODES;
  const GAME_VECTOR_LENGTH = DEFENDER_AT + NODES;
  const [FRESH, TIRED, FORT] = [0, 1, 2];

  class GameState {
    constructor() {
      this.vector = new Uint8Array(GAME_VECTOR_LENGTH);
      this.british_cards.fill(1);
      this.mysore_cards.fill(1);
      this.attacker = NO_UNIT;
      this.defender = NO_UNIT;
      this.card_strength = 0;
      this.to_move = BRITISH_MOVE;
      this.turn = 1;
      // random discards still owed by each side
      this.bluck = 0;
      this.mluck = 0;
    }

    default_setup() {
      for (const name of ['Bombay', 'Hyderabad', 'Madras', 'Travancore']) this.set_node_fresh_army(NODE_TO_IDX[name]);
      for (const name of ['Darwar', 'Chitaldoorg', 'Mangalore', 'Bangalore', 'Seringapatam', 'Erode', 'Coimbatore', 'Mahé', 'Dindigul']) {
        this.set_node_fort(NODE_TO_IDX[name]);
      }
    }

    copy() {
      const clone = Object.assign(new GameState(), this);
      clone.vector = this.vector.slice();
      return clone;
    }

    units(unit) {
      return Uint8Array.from({ length: NODES }, (_, node) => this.vector[UNITS_AT + 3 * node + unit]);
    }

    set_unit(node, unit) {
      this.set_node_empty(node);
      this.vector[UNITS_AT + 3 * node + unit] = 1;
    }

    set_node_fresh_army(node) {
      this.set_unit(node, FRESH);
    }

    set_node_tired_army(node) {
      this.set_unit(node, TIRED);
    }

    set_node_fort(node) {
      this.set_unit(node, FORT);
    }

    set_node_empty(node) {
      this.vector.fill(0, UNITS_AT + 3 * node, UNITS_AT + 3 * node + 3);
    }

    clear_battle() {
      this.attacker = NO_UNIT;
      this.defender = NO_UNIT;
      this.card_strength = 0;
    }

    get fresh_armies() {
      return this.units(FRESH);
    }

    get tired_armies() {
      return this.units(TIRED);
    }

    get forts() {
      return this.units(FORT);
    }

    get empty() {
      const [fresh, tired, forts] = [this.fresh_armies, this.tired_armies, this.forts];
      return fresh.map((_, node) => fresh[node] || tired[node] || forts[node] ? 0 : 1);
    }

    get mysore_cards() {
      return this.vector.subarray(MYSORE_CARDS_AT, MYSORE_CARDS_AT + CARDS);
    }

    get british_cards() {
      return this.vector.subarray(BRITISH_CARDS_AT, BRITISH_CARDS_AT + CARDS);
    }

    // Each one-hot field is kept as a number beside its bits; NO_UNIT sets no bit
    set_one_hot(at, size, index) {
      this.vector.fill(0, at, at + size);
      if (index !== NO_UNIT) this.vector[at + index] = 1;
    }

    get to_move() {
      return this._to_move;
    }

    set to_move(value) {
      this._to_move = value % WHO_TO_MOVE.length;
      this.set_one_hot(TO_MOVE_AT, WHO_TO_MOVE.length, this._to_move);
    }

    get turn() {
      return this._turn;
    }

    set turn(value) {
      this._turn = value;
      this.set_one_hot(TURN_AT, TURNS, value - 1);
    }

    get attacker() {
      return this._attacker;
    }

    set attacker(value) {
      this._attacker = value;
      this.set_one_hot(ATTACKER_AT, NODES, value);
    }

    get defender() {
      return this._defender;
    }

    set defender(value) {
      this._defender = value;
      this.set_one_hot(DEFENDER_AT, NODES, value);
    }

    get card_strength() {
      return this._card_strength;
    }

    set card_strength(value) {
      this._card_strength = value;
      this.set_one_hot(STRENGTH_AT, 4, value);
    }

    get is_battle() {
      return this.attacker !== NO_UNIT;
    }

    get is_luck() {
      return Boolean(this.bluck || this.mluck);
    }

    turn_refresh() {
      this.turn += 1;
      // armies tired last turn are fresh again
      for (let node = 0; node < NODES; node++) {
        const at = UNITS_AT + 3 * node;
        this.vector[at + FRESH] = this.vector[at + TIRED];
        this.vector[at + TIRED] = 0;
      }
      this.british_cards.fill(1);
      this.mysore_cards.fill(1);
      this.bluck = 0;
      this.mluck = 0;
    }

    toString() {
      return Array.from(this.vector).join('');
    }

    static read_str(bits) {
      const state = new GameState();
      state.vector = Uint8Array.from(bits, Number);
      const one_hot = (at, size) => state.vector.subarray(at, at + size).indexOf(1);
      state._turn = one_hot(TURN_AT, TURNS) + 1;
      state._to_move = one_hot(TO_MOVE_AT, WHO_TO_MOVE.length);
      state._card_strength = one_hot(STRENGTH_AT, 4);
      state._attacker = one_hot(ATTACKER_AT, NODES);
      state._defender = one_hot(DEFENDER_AT, NODES);
      return state;
    }
  }

  global.GameState = GameState;
})(self);
