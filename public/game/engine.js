// Legal moves, ported from game/engine.py
(function (global) {
  'use strict';

  const {
    INDEX_MAP, CARD_VALUE, NODES, CARDS, ADJACENCY_MATRIX,
    KEYS, COASTAL, MOVES, MOVE_AT, MOVE_VECTOR_LENGTH, MYSORE_CARDS, BRITISH_CARDS, BRITISH_ARMY, MYSORE_CARD
  } = global.Constants;

  function getLegalMoves(state) {
    const fresh = state.fresh_armies;
    const tired = state.tired_armies;
    const forts = state.forts;
    const empty = state.empty;
    const armies = fresh.map((isFresh, node) => isFresh || tired[node]);
    const legalDest = empty.map((isEmpty, node) => isEmpty || forts[node]);
    if (state.is_battle) legalDest[state.defender] = 0;

    const mask = new Uint8Array(MOVE_VECTOR_LENGTH);
    const allow = (name, idx = 0) => mask[MOVE_AT[name] + idx] = 1;
    const eachNode = (name, legal) => {
      for (let node = 0; node < NODES; node++) if (legal(node)) allow(name, node);
    };
    // edge and coastal moves, by the nodes they join
    const eachPath = (name, legal) => {
      for (let move = MOVE_AT[name]; MOVES[move]?.name === name; move++) {
        if (legal(MOVES[move].from, MOVES[move].to)) mask[move] = 1;
      }
    };
    // any card adds its strength to a battle, or draws a used card of lower strength
    const cardPlays = (cards, names, power, pass) => {
      for (let card = 0; card < CARDS; card++) {
        if (!cards[card]) continue;
        if (state.is_battle) allow(power, card);
        for (let used = 0; used < CARDS; used++) {
          if (!cards[used] && CARD_VALUE[used] < CARD_VALUE[card]) allow(`Draw ${names[card]}`, used);
        }
      }
      allow(pass);
    };

    if (state.to_move === BRITISH_ARMY) {
      eachPath('Move', (src, dest) => fresh[src] && legalDest[dest]);
      eachNode('Tire', node => fresh[node]);
    } else if (state.to_move === MYSORE_CARD) {
      const cards = state.mysore_cards;
      if (cards[1]) eachNode('Sepoy Mutiny', node => armies[node] && !KEYS[node]);
      if (cards[2]) eachNode('French Alliance', node => empty[node] && forts.some((fort, f) => fort && ADJACENCY_MATRIX[f][node]));
      if (cards[3]) eachNode('Monsoon', node => fresh[node]);
      if (cards[4]) allow('Cavalry Raid');
      if (cards[5]) eachPath('Sea Trade', (coast, node) => forts[coast] && empty[node]);
      cardPlays(cards, MYSORE_CARDS, 'Mysore Power', 'Pass Mysore');
    } else {
      const cards = state.british_cards;
      if (cards[1]) eachNode('Highlanders', node => empty[node] && COASTAL[node]);
      if (cards[2]) eachPath('Royal Navy', (node, coast) => armies[node] && legalDest[coast]);
      if (cards[3]) eachPath('Divide and Rule', (src, dest) => forts[src] && !KEYS[src] && empty[dest]);
      if (cards[4]) eachPath('Force March', (src, dest) => tired[src] && legalDest[dest]);
      if (cards[5]) eachNode('Princely States', node => empty[node] && KEYS[node]);
      cardPlays(cards, BRITISH_CARDS, 'British Power', 'Pass British');
    }
    return mask;
  }

  function describe({ type, idx, from, to }) {
    switch (type) {
      case 'node': return INDEX_MAP[idx];
      case 'edge':
      case 'coastal': return `${INDEX_MAP[from]} -> ${INDEX_MAP[to]}`;
      case 'bcard': return BRITISH_CARDS[idx];
      case 'mcard': return MYSORE_CARDS[idx];
      case 'blank': return '-';
    }
  }

  // Legal moves as the page lists them: index, name, and the nodes or card they act on
  function legalMovesDict(mask) {
    return MOVES.flatMap((move, idx) => mask[idx] ? [{ idx, type: move.name, desc: describe(move) }] : []);
  }

  global.Engine = { getLegalMoves, legalMovesDict };
})(self);
