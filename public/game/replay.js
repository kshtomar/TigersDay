// Algebraic notation, ported from game/replay.py
(function (global) {
  'use strict';

  const { NODES_ABBREV, MOVES, MYSORE_CARDS, BRITISH_CARDS, CARDS_ABBREV } = global.Constants;

  // x marks an attack on a fort, and a card played for its strength
  function notateMove(state, move) {
    const { name, type, idx, from, to } = MOVES[move];
    const prefix = CARDS_ABBREV[name] ? `${CARDS_ABBREV[name]}:` : '';
    switch (type) {
      case 'node':
        return prefix + NODES_ABBREV[idx];
      case 'edge':
      case 'coastal': {
        const attack = ['Move', 'Force March', 'Royal Navy'].includes(name) && state.forts[to];
        return prefix + NODES_ABBREV[from] + (attack ? 'x' : '>') + NODES_ABBREV[to];
      }
      case 'bcard':
      case 'mcard': {
        const card = CARDS_ABBREV[(type === 'bcard' ? BRITISH_CARDS : MYSORE_CARDS)[idx]];
        return name.endsWith('Power') ? `${card}:x` : prefix + card;
      }
      case 'blank':
        return name === 'Cavalry Raid' ? prefix : 'pass';
    }
  }

  global.Replay = { notateMove };
})(self);
