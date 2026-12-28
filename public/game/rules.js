// The rules, from game/*.py. A position is a plain object that plays never change in place.

export const SPACES = [
  'Bombay', 'Hyderabad', 'Madras', 'Seringapatam', 'Coimbatore',
  'Satara', 'Raichur', 'Masulipatam', 'Goa', 'Darwar',
  'Anantapur', 'Chitaldoorg', 'Mangalore', 'Bangalore', 'Vellore',
  'Mahé', 'Pondicherry', 'Erode', 'Trichy', 'Alwaye',
  'Dindigul', 'Ramnad', 'Travancore', 'Ceylon', 'Poona',
];
const SHORT = [
  'bom', 'hyd', 'mad', 'srp', 'cbt', 'sat', 'rch', 'msp', 'goa', 'dwr', 'ant', 'ctd', 'mlr',
  'blr', 'vlr', 'mhe', 'pdc', 'erd', 'tri', 'alw', 'dng', 'rmd', 'trv', 'cyl', 'pna',
];
// the network numbers moves by these lists, so their order matters
const ROADS_FROM = [
  [5, 8, 24], [6, 7, 10, 24], [7, 10, 14, 16], [12, 13, 15, 17], [15, 17, 19, 20],
  [0, 6, 9, 24], [1, 5, 10, 11], [1, 2], [0, 9, 12], [5, 8, 11],
  [1, 2, 6, 14], [6, 9, 12, 13], [3, 8, 11], [3, 11, 14], [2, 10, 13, 17],
  [3, 4], [2, 17, 18], [3, 4, 14, 16, 18], [16, 17, 20, 23], [4, 21, 22],
  [4, 18, 21], [19, 20, 22, 23], [19, 21, 23], [18, 21, 22], [0, 1, 5],
];
const COASTS = [0, 2, 7, 8, 12, 15, 16, 21, 22, 23];
export const isKey = space => space < 5;
const isCoast = space => COASTS.includes(space);

export const [EMPTY, FRESH, TIRED, FORT] = [0, 1, 2, 3];
const isArmy = unit => unit === FRESH || unit === TIRED;

export const SIDES = ['british', 'mysore'];
export const other = side => side === 'british' ? 'mysore' : 'british';
export const CARDS = {
  british: ['Wall Breach', 'Highlanders', 'Royal Navy', 'Divide and Rule', 'Force March', 'Princely States'],
  mysore: ['Iron Rockets', 'Sepoy Mutiny', 'French Alliance', 'Monsoon', 'Cavalry Raid', 'Sea Trade'],
};
export const NUMBERS = [3, 2, 2, 1, 1, 1];
const initials = card => ({ 'Monsoon': 'MS', 'Highlanders': 'HL' })[card] ?? card.replace(' and', '').split(' ').map(word => word[0]).join('');

export const [MARCH, MYSORE_CARD, BRITISH_CARD] = [0, 1, 2];
export const sideToMove = state => state.step === MYSORE_CARD ? 'mysore' : 'british';
export const WARS = 4;

export function setup() {
  const units = new Uint8Array(SPACES.length);
  for (const name of ['Bombay', 'Hyderabad', 'Madras', 'Travancore']) units[SPACES.indexOf(name)] = FRESH;
  for (const name of ['Darwar', 'Chitaldoorg', 'Mangalore', 'Bangalore', 'Seringapatam', 'Erode', 'Coimbatore', 'Mahé', 'Dindigul']) units[SPACES.indexOf(name)] = FORT;
  return { units, british: fullHand(), mysore: fullHand(), war: 1, step: MARCH, battle: null, owed: { british: 0, mysore: 0 } };
}
const fullHand = () => Array(6).fill(true);

// Every move the network can choose, in its order.
// use: march, rest, text, strength, draw or pass; clicks: the spaces it is played through
export const MOVES = (() => {
  const roads = ROADS_FROM.flatMap((ends, from) => ends.map(to => [from, to]));
  const spaces = SPACES.map((_, space) => [space]);
  const sea = spaces.flatMap(([space]) => COASTS.map(coast => [space, coast]));
  const text = (side, card, paths) => paths.map(clicks => ({ side, use: 'text', card, clicks }));
  const each = (side, use, card) => fullHand().map((_, i) => ({ side, use, card: card ?? i, drawn: use === 'draw' ? i : undefined, clicks: [] }));
  return [
    ...roads.map(clicks => ({ side: 'british', use: 'march', clicks })),
    ...spaces.map(clicks => ({ side: 'british', use: 'rest', clicks })),
    ...text('mysore', 1, spaces),
    ...text('mysore', 2, spaces),
    ...text('mysore', 3, spaces),
    ...text('mysore', 4, [[]]),
    ...text('mysore', 5, sea.map(([space, coast]) => [coast, space])),
    ...each('mysore', 'strength'),
    ...[0, 1, 2].flatMap(card => each('mysore', 'draw', card)),
    { side: 'mysore', use: 'pass', clicks: [] },
    ...text('british', 1, spaces),
    ...text('british', 2, sea),
    ...text('british', 3, roads),
    ...text('british', 4, roads),
    ...text('british', 5, spaces),
    ...each('british', 'strength'),
    ...[0, 1, 2].flatMap(card => each('british', 'draw', card)),
    { side: 'british', use: 'pass', clicks: [] },
  ].map((move, id) => ({ id, ...move }));
})();
const MOVES_AT = [MARCH, MYSORE_CARD, BRITISH_CARD].map(step => MOVES.filter(({ side, use }) =>
  step === MARCH ? use === 'march' || use === 'rest' : side === sideToMove({ step }) && use !== 'march' && use !== 'rest'));

// Whether a card's text can be played through these spaces
const CARD_TEXT = {
  mysore: {
    1: ({ units }, space) => isArmy(units[space]) && !isKey(space),
    2: ({ units }, space) => units[space] === EMPTY && ROADS_FROM[space].some(next => units[next] === FORT),
    3: ({ units }, space) => units[space] === FRESH,
    4: () => true,
    5: ({ units }, from, to) => units[from] === FORT && units[to] === EMPTY,
  },
  british: {
    1: ({ units }, space) => units[space] === EMPTY && isCoast(space),
    2: (state, from, to) => isArmy(state.units[from]) && canEnter(state, to),
    3: ({ units }, from, to) => units[from] === FORT && !isKey(from) && units[to] === EMPTY,
    4: (state, from, to) => state.units[from] === TIRED && canEnter(state, to),
    5: ({ units }, space) => units[space] === EMPTY && isKey(space),
  },
};
const canEnter = ({ units, battle }, space) => !isArmy(units[space]) && battle?.to !== space;

function isLegal(state, { side, use, card, drawn, clicks: [from, to] }) {
  switch (use) {
    case 'march': return state.units[from] === FRESH && canEnter(state, to);
    case 'rest': return state.units[from] === FRESH;
    case 'text': return state[side][card] && CARD_TEXT[side][card](state, from, to);
    case 'strength': return state[side][card] && state.battle !== null;
    case 'draw': return state[side][card] && !state[side][drawn] && NUMBERS[drawn] < NUMBERS[card];
    case 'pass': return true;
  }
}
export const legalMoves = state => MOVES_AT[state.step].filter(move => isLegal(state, move));

// Armies less forts next to a space
function advantage(units, space) {
  return ROADS_FROM[space].reduce((sum, next) => sum + isArmy(units[next]) - (units[next] === FORT), 0);
}
export const battleStrength = ({ units, battle }) => advantage(units, battle.to) - battle.strength;

// Changes a copied position: both battles are judged before either army moves in
function resolveBattles(next, britishStrength, second) {
  const battles = [];
  if (next.battle) battles.push({ ...next.battle, won: battleStrength(next) + britishStrength > 0, arrives: TIRED });
  if (second) battles.push({ ...second, won: advantage(next.units, second.to) > 0, arrives: next.units[second.from] });
  for (const { from, to, won, arrives } of battles) {
    next.owed[won ? 'mysore' : 'british']++;
    if (won) [next.units[from], next.units[to]] = [EMPTY, arrives];
  }
  next.battle = null;
}

// An army a card moves fights a fort at once, and leaves any battle it had started
function marchByCard(next, from, to) {
  const second = next.units[to] === FORT ? { from, to } : null;
  if (next.battle?.from === from) next.battle = null;
  if (second) resolveBattles(next, 0, second);
  else [next.units[from], next.units[to]] = [EMPTY, next.units[from]];
}

// A fort that leaves a battle lets the attacker in
function moveFort(next, from, to) {
  next.units[from] = EMPTY;
  if (next.battle?.to === from) {
    [next.units[next.battle.from], next.units[from]] = [EMPTY, TIRED];
    next.battle = null;
  }
  next.units[to] = FORT;
}

const PLAY_TEXT = {
  mysore: {
    1: (next, space) => {
      if (next.battle?.from === space) next.battle = null;
      next.units[space] = EMPTY;
    },
    2: (next, space) => { next.units[space] = FORT; },
    3: (next, space) => { next.units[space] = TIRED; },
    4: next => { next.owed.british++; },
    5: moveFort,
  },
  british: {
    1: (next, space) => { next.units[space] = FRESH; },
    2: marchByCard,
    3: moveFort,
    4: marchByCard,
    5: (next, space) => { next.units[space] = TIRED; },
  },
};

const copy = state => ({ ...state, units: state.units.slice(), british: [...state.british], mysore: [...state.mysore], owed: { ...state.owed } });

// The position after a move, which may still owe random discards
export function play(state, { side, use, card, drawn, clicks: [from, to] }) {
  const next = copy(state);
  if (card !== undefined) next[side][card] = false;
  switch (use) {
    case 'march':
      if (state.units[to] === FORT) {
        next.units[from] = TIRED;
        next.battle = { from, to, strength: 0 };
      } else {
        [next.units[from], next.units[to]] = [EMPTY, TIRED];
      }
      break;
    case 'rest': next.units[from] = TIRED; break;
    case 'text': PLAY_TEXT[side][card](next, from, to); break;
    case 'draw': next[side][drawn] = true; break;
    case 'strength':
      if (side === 'mysore') next.battle = { ...next.battle, strength: NUMBERS[card] };
      else resolveBattles(next, NUMBERS[card]);
      break;
  }
  if (state.step === BRITISH_CARD) {
    resolveBattles(next, 0);
    if (state.war < WARS && !next.units.includes(FRESH)) refresh(next);
  }
  next.step = (state.step + 1) % 3;
  return next;
}

function refresh(next) {
  next.war++;
  next.units = next.units.map(unit => unit === TIRED ? FRESH : unit);
  next.british = fullHand();
  next.mysore = fullHand();
  next.owed = { british: 0, mysore: 0 };
}

export const owesDiscard = ({ owed }) => owed.british + owed.mysore > 0;

// Each way the next random discard can fall, British first
export function discards(state) {
  const side = state.owed.british ? 'british' : 'mysore';
  const held = state[side].flatMap((has, card) => has ? [card] : []);
  return (held.length ? held : [null]).map(card => {
    const next = copy(state);
    next.owed[side]--;
    if (card !== null) next[side][card] = false;
    return next;
  });
}
export function discardAtRandom(state) {
  while (owesDiscard(state)) {
    const ways = discards(state);
    state = ways[Math.floor(Math.random() * ways.length)];
  }
  return state;
}

export function winner({ units, step }) {
  if (SPACES.every((_, space) => !isKey(space) || isArmy(units[space]))) return 'british';
  // a new war makes armies Fresh, so none are left only when the wars or the armies are over
  return step === MARCH && !units.includes(FRESH) ? 'mysore' : null;
}

// The 148 bits the network reads, which are also a saved game
const oneHot = (size, index) => Array.from({ length: size }, (_, i) => i === index ? 1 : 0);
export function encode({ units, british, mysore, war, step, battle }) {
  return [
    ...british.map(Number), ...mysore.map(Number),
    ...Array.from(units, unit => oneHot(3, unit - 1)).flat(),
    ...oneHot(WARS, war - 1), ...oneHot(3, step), ...oneHot(4, battle?.strength ?? 0),
    ...oneHot(SPACES.length, battle?.from), ...oneHot(SPACES.length, battle?.to),
  ];
}
export const save = state => encode(state).join('');
export function load(text) {
  const bits = Array.from(text, Number);
  const take = size => bits.splice(0, size);
  const [british, mysore] = [take(6).map(Boolean), take(6).map(Boolean)];
  const units = Uint8Array.from(SPACES, () => take(3).indexOf(1) + 1);
  const [war, step, strength, from, to] = [take(WARS).indexOf(1) + 1, take(3).indexOf(1), take(4).indexOf(1), take(SPACES.length).indexOf(1), take(SPACES.length).indexOf(1)];
  return { units, british, mysore, war, step, battle: from < 0 ? null : { from, to, strength }, owed: { british: 0, mysore: 0 } };
}

// x marks an attack, or a card played for its number
export function notate({ units }, { side, use, card, drawn, clicks }) {
  if (use === 'pass') return 'pass';
  const spaces = clicks.map(space => SHORT[space]).join(units[clicks[1]] === FORT ? 'x' : '>');
  if (card === undefined) return spaces;
  const suffix = use === 'strength' ? 'x' : use === 'draw' ? initials(CARDS[side][drawn]) : spaces;
  return `${initials(CARDS[side][card])}:${suffix}`;
}

export function describe({ side, use, card, drawn, clicks }) {
  const spaces = clicks.map(space => SPACES[space]).join(' to ');
  switch (use) {
    case 'march': return spaces;
    case 'rest': return `Rest ${spaces}`;
    case 'text': return [CARDS[side][card], spaces].filter(Boolean).join(', ');
    case 'strength': return `${CARDS[side][card]} for ${NUMBERS[card]} Strength`;
    case 'draw': return `${CARDS[side][card]} to draw ${CARDS[side][drawn]}`;
    case 'pass': return 'Pass';
  }
}
