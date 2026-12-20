// Board, cards and move space, ported from game/constants.py
(function (global) {
  'use strict';

  const EDGE_SOURCES = [
    // 0: Bombay | 1: Hyderabad | 2: Madras | 3: Seringapatam | 4: Coimbatore
    0, 0, 0,    1, 1, 1, 1,   2, 2, 2, 2,   3, 3, 3, 3,   4, 4, 4, 4,
    // 5: Satara | 6: Raichur | 7: Masulipatam | 8: Goa | 9: Darwar
    5, 5, 5, 5, 6, 6, 6, 6,   7, 7,         8, 8, 8,      9, 9, 9,
    // 10: Anantapur | 11: Chitaldoorg | 12: Mangalore | 13: Bangalore | 14: Vellore
    10, 10, 10, 10, 11, 11, 11, 11, 12, 12, 12, 13, 13, 13, 14, 14, 14, 14,
    // 15: Mahé | 16: Pondicherry | 17: Erode | 18: Trichy | 19: Alwaye
    15, 15,     16, 16, 16,   17, 17, 17, 17, 17, 18, 18, 18, 18, 19, 19, 19,
    // 20: Dindigul | 21: Ramnad | 22: Travancore | 23: Ceylon | 24: Poona
    20, 20, 20, 21, 21, 21, 21, 22, 22, 22, 23, 23, 23, 24, 24, 24
  ];

  const EDGE_DESTS = [
    // 0: Bombay | 1: Hyderabad | 2: Madras | 3: Seringapatam | 4: Coimbatore
    5, 8, 24,   6, 7, 10, 24, 7, 10, 14, 16, 12, 13, 15, 17, 15, 17, 19, 20,
    // 5: Satara | 6: Raichur | 7: Masulipatam | 8: Goa | 9: Darwar
    0, 6, 9, 24, 1, 5, 10, 11, 1, 2,        0, 9, 12,     5, 8, 11,
    // 10: Anantapur | 11: Chitaldoorg | 12: Mangalore | 13: Bangalore | 14: Vellore
    1, 2, 6, 14, 6, 9, 12, 13, 3, 8, 11,    3, 11, 14,    2, 10, 13, 17,
    // 15: Mahé | 16: Pondicherry | 17: Erode | 18: Trichy | 19: Alwaye
    3, 4,       2, 17, 18,    3, 4, 14, 16, 18, 16, 17, 20, 23, 4, 21, 22,
    // 20: Dindigul | 21: Ramnad | 22: Travancore | 23: Ceylon | 24: Poona
    4, 18, 21,  19, 20, 22, 23, 19, 21, 23, 18, 21, 22,   0, 1, 5
  ];

  const INDEX_MAP = [
    'Bombay', 'Hyderabad', 'Madras', 'Seringapatam', 'Coimbatore',
    'Satara', 'Raichur', 'Masulipatam', 'Goa', 'Darwar',
    'Anantapur', 'Chitaldoorg', 'Mangalore', 'Bangalore', 'Vellore',
    'Mahé', 'Pondicherry', 'Erode', 'Trichy', 'Alwaye',
    'Dindigul', 'Ramnad', 'Travancore', 'Ceylon', 'Poona'
  ];
  const NODE_TO_IDX = Object.fromEntries(INDEX_MAP.map((name, i) => [name, i]));

  const NODES_ABBREV = [
    'bom', 'hyd', 'mad', 'srp', 'cbt',
    'sat', 'rch', 'msp', 'goa', 'dwr',
    'ant', 'ctd', 'mlr', 'blr', 'vlr',
    'mhe', 'pdc', 'erd', 'tri', 'alw',
    'dng', 'rmd', 'trv', 'cyl', 'pna'
  ];

  const CARD_VALUE = [3, 2, 2, 1, 1, 1];
  const EDGES = EDGE_SOURCES.length;
  const NODES = INDEX_MAP.length;
  const CARDS = CARD_VALUE.length;
  const TURNS = 4;
  const NO_UNIT = -1;

  const BRITISH_WIN = 1;
  const MYSORE_WIN = -1;

  const BRITISH_ARMY = 0;
  const MYSORE_CARD = 1;
  const BRITISH_CARD = 2;

  const ADJACENCY_MATRIX = Array.from({ length: NODES }, () => new Uint8Array(NODES));
  EDGE_SOURCES.forEach((src, i) => ADJACENCY_MATRIX[src][EDGE_DESTS[i]] = 1);

  // Bombay, Hyderabad, Madras, Seringapatam, Coimbatore
  const KEYS = new Uint8Array([
    1, 1, 1, 1, 1, 0, 0, 0,
    0, 0, 0, 0, 0, 0, 0, 0,
    0, 0, 0, 0, 0, 0, 0, 0, 0
  ]);

  // Bombay, Madras, Masulipatam, Goa, Mangalore, Mahé, Pondicherry, Ramnad, Travancore, Ceylon
  const COASTAL = new Uint8Array([
    1, 0, 1, 0, 0, 0, 0, 1,
    1, 0, 0, 0, 1, 0, 0, 1,
    1, 0, 0, 0, 0, 1, 1, 1, 0
  ]);
  const COASTAL_INDICES = [...COASTAL.keys()].filter(i => COASTAL[i]);

  const MOVE_SPACE = [
    ['Move', EDGES, 'edge'],
    ['Tire', NODES, 'node'],
    ['Sepoy Mutiny', NODES, 'node'],
    ['French Alliance', NODES, 'node'],
    ['Monsoon', NODES, 'node'],
    ['Cavalry Raid', 1, 'blank'],
    ['Sea Trade', NODES * COASTAL_INDICES.length, 'coastal'],
    ['Mysore Power', CARDS, 'mcard'],
    ['Draw Iron Rockets', CARDS, 'mcard'],
    ['Draw Sepoy Mutiny', CARDS, 'mcard'],
    ['Draw French Alliance', CARDS, 'mcard'],
    ['Pass Mysore', 1, 'blank'],
    ['Highlanders', NODES, 'node'],
    ['Royal Navy', NODES * COASTAL_INDICES.length, 'coastal'],
    ['Divide and Rule', EDGES, 'edge'],
    ['Force March', EDGES, 'edge'],
    ['Princely States', NODES, 'node'],
    ['British Power', CARDS, 'bcard'],
    ['Draw Wall Breach', CARDS, 'bcard'],
    ['Draw Highlanders', CARDS, 'bcard'],
    ['Draw Royal Navy', CARDS, 'bcard'],
    ['Pass British', 1, 'blank']
  ];

  const WHO_TO_MOVE = ['British Move', 'Mysore Card', 'British Card'];
  const MYSORE_CARDS = ['Iron Rockets', 'Sepoy Mutiny', 'French Alliance', 'Monsoon', 'Cavalry Raid', 'Sea Trade'];
  const BRITISH_CARDS = ['Wall Breach', 'Highlanders', 'Royal Navy', 'Divide and Rule', 'Force March', 'Princely States'];

  const CARDS_ABBREV = {
    'Iron Rockets': 'IR', 'Sepoy Mutiny': 'SM', 'French Alliance': 'FA',
    'Monsoon': 'MS', 'Cavalry Raid': 'CR', 'Sea Trade': 'ST',
    'Wall Breach': 'WB', 'Highlanders': 'HL', 'Royal Navy': 'RN',
    'Divide and Rule': 'DR', 'Force March': 'FM', 'Princely States': 'PS',
    'Draw Iron Rockets': 'IR', 'Draw Sepoy Mutiny': 'SM', 'Draw French Alliance': 'FA',
    'Draw Wall Breach': 'WB', 'Draw Highlanders': 'HL', 'Draw Royal Navy': 'RN'
  };

  // Each move of the move vector, as its name, type, index within the name, and for a path, the nodes it joins;
  // Royal Navy moves an army onto a coast, Sea Trade moves a fort off one
  const MOVES = MOVE_SPACE.flatMap(([name, size, type]) => Array.from({ length: size }, (_, idx) => {
    const move = { name, type, idx };
    if (type === 'edge') [move.from, move.to] = [EDGE_SOURCES[idx], EDGE_DESTS[idx]];
    if (type === 'coastal') {
      const node = Math.floor(idx / COASTAL_INDICES.length);
      const coast = COASTAL_INDICES[idx % COASTAL_INDICES.length];
      [move.from, move.to] = name === 'Royal Navy' ? [node, coast] : [coast, node];
    }
    return move;
  }));
  // where each name's moves start
  const MOVE_AT = Object.fromEntries(MOVE_SPACE.map(([name]) => [name, MOVES.findIndex(move => move.name === name)]));
  const MOVE_VECTOR_LENGTH = MOVES.length;

  global.Constants = {
    EDGE_SOURCES, EDGE_DESTS, INDEX_MAP, NODE_TO_IDX, NODES_ABBREV, CARD_VALUE,
    EDGES, NODES, CARDS, TURNS, NO_UNIT, ADJACENCY_MATRIX,
    BRITISH_WIN, MYSORE_WIN, BRITISH_ARMY, MYSORE_CARD, BRITISH_CARD,
    KEYS, COASTAL, COASTAL_INDICES, MOVE_SPACE, MOVES, MOVE_AT, MOVE_VECTOR_LENGTH,
    WHO_TO_MOVE, MYSORE_CARDS, BRITISH_CARDS, CARDS_ABBREV
  };
})(self);
