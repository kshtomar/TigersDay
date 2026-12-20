// Moves, battles, random discards and the winner, ported from game/updater.py
(function (global) {
  'use strict';

  const { CARD_VALUE, NODES, NO_UNIT, BRITISH_WIN, MYSORE_WIN, BRITISH_MOVE, BRITISH_CARD, ADJACENCY_MATRIX, KEYS, MOVES, MYSORE_CARDS, BRITISH_CARDS } = global.Constants;

  // 1 when British hold all keys, -1 when Mysore survive, 0 while the game goes on
  function getStateWinner(state) {
    const fresh = state.fresh_armies;
    const tired = state.tired_armies;
    if (KEYS.every((key, node) => !key || fresh[node] || tired[node])) return BRITISH_WIN;
    // turn_refresh leaves British without fresh armies only when they have no armies
    if (state.to_move === BRITISH_MOVE && !fresh.includes(1)) return MYSORE_WIN;
    return 0;
  }

  // Armies next to the defender, less the forts next to it
  function battleStrength(state, defender) {
    const fresh = state.fresh_armies;
    const tired = state.tired_armies;
    const forts = state.forts;
    let strength = 0;
    for (let node = 0; node < NODES; node++) {
      if (ADJACENCY_MATRIX[defender][node]) strength += (fresh[node] || tired[node]) - forts[node];
    }
    return strength;
  }

  function isBattleWon(state, defender, netCardStrength) {
    return battleStrength(state, defender) + netCardStrength > 0;
  }

  // An army moving keeps its fresh or tired side
  function moveArmy(state, from, to) {
    const fresh = state.fresh_armies[from];
    state.set_node_empty(from);
    if (fresh) state.set_node_fresh_army(to);
    else state.set_node_tired_army(to);
  }

  // Resolves the pending battle with a card strength, then a new one from attacker to defender with none
  function resolveBattles(state, attacker, defender, netCardStrength) {
    const pending = state.is_battle;
    const pendingWon = pending && isBattleWon(state, state.defender, netCardStrength);
    const newWon = attacker !== NO_UNIT && isBattleWon(state, defender, 0);
    // the loser of each battle discards at random
    if (pending) pendingWon ? state.mluck++ : state.bluck++;
    if (attacker !== NO_UNIT) newWon ? state.mluck++ : state.bluck++;
    if (pendingWon) {
      state.set_node_tired_army(state.defender);
      state.set_node_empty(state.attacker);
    }
    if (newWon) moveArmy(state, attacker, defender);
    state.clear_battle();
  }

  // A fort under attack that moves away leaves its space to the attacker
  function moveFort(next, state, from, to) {
    if (state.defender === from) {
      next.set_node_tired_army(from);
      next.set_node_empty(state.attacker);
      next.clear_battle();
    } else {
      next.set_node_empty(from);
    }
    next.set_node_fort(to);
  }

  // A card move into a fort fights at once, calling off any battle the army had started
  function marchArmy(next, state, from, to) {
    if (state.attacker === from) next.clear_battle();
    if (state.forts[to]) resolveBattles(next, from, to, -state.card_strength);
    else moveArmy(next, from, to);
  }

  function getNextState(state, move) {
    const next = state.copy();
    const { name, idx, from, to } = MOVES[move];

    // a card played for its text or to draw is used up, and the card drawn comes back
    const card = name.replace('Draw ', '');
    for (const [names, cards] of [[MYSORE_CARDS, next.mysore_cards], [BRITISH_CARDS, next.british_cards]]) {
      if (!names.includes(card)) continue;
      cards[names.indexOf(card)] = 0;
      if (card !== name) cards[idx] = 1;
    }

    switch (name) {
      case 'Move':
        next.set_node_tired_army(from);
        if (state.forts[to]) {
          next.attacker = from;
          next.defender = to;
          next.card_strength = 0;
        } else {
          moveArmy(next, from, to);
        }
        break;
      case 'Tire':
      case 'Monsoon':
      case 'Princely States':
        next.set_node_tired_army(idx);
        break;
      case 'Sepoy Mutiny':
        if (state.attacker === idx) next.clear_battle();
        next.set_node_empty(idx);
        break;
      case 'French Alliance':
        next.set_node_fort(idx);
        break;
      case 'Highlanders':
        next.set_node_fresh_army(idx);
        break;
      case 'Cavalry Raid':
        next.bluck += 1;
        break;
      case 'Sea Trade':
      case 'Divide and Rule':
        moveFort(next, state, from, to);
        break;
      case 'Royal Navy':
      case 'Force March':
        marchArmy(next, state, from, to);
        break;
      case 'Mysore Power':
        next.mysore_cards[idx] = 0;
        next.card_strength = CARD_VALUE[idx];
        break;
      case 'British Power':
        next.british_cards[idx] = 0;
        resolveBattles(next, NO_UNIT, NO_UNIT, CARD_VALUE[idx] - state.card_strength);
        break;
    }

    // the impulse ends after the British card, and the turn once no army is fresh
    if (state.to_move === BRITISH_CARD) {
      resolveBattles(next, NO_UNIT, NO_UNIT, -state.card_strength);
      if (state.turn !== 4 && !next.fresh_armies.includes(1)) next.turn_refresh();
    }
    next.to_move += 1;
    return next;
  }

  // Each card the next discard could take, British first; a side with no cards left skips it
  function getLuckOutcomes(state) {
    if (!state.is_luck) return [state];
    const [owed, hand] = state.bluck ? ['bluck', 'british_cards'] : ['mluck', 'mysore_cards'];
    const discard = card => {
      const outcome = state.copy();
      outcome[owed] -= 1;
      if (card !== undefined) outcome[hand][card] = 0;
      return outcome;
    };
    const held = [...state[hand].keys()].filter(card => state[hand][card]);
    return held.length ? held.map(card => discard(card)) : [discard()];
  }

  // Random discards until a side is to move
  function resolveLuck(state) {
    while (state.is_luck) {
      const outcomes = getLuckOutcomes(state);
      state = outcomes[Math.floor(Math.random() * outcomes.length)];
    }
    return state;
  }

  global.Updater = { getNextState, getStateWinner, battleStrength, isBattleWon, getLuckOutcomes, resolveLuck };
})(self);
