// Lessons in the words of the rulebook, with moves played on a piece of the board
import { SPACES, FRESH, TIRED, FORT, MARCH, MYSORE_CARD, BRITISH_CARD, CARDS, NUMBERS, setup, legalMoves, play, discardAtRandom } from './rules.js';
import { targets } from './selection.js';
import { makeBoard } from './board.js';
import { makeHand, withPieces } from './cards.js';

const STEP_MS = 1700;
const at = name => SPACES.indexOf(name);

// Hyderabad and Mangalore keep a side from being wiped out
function position(units, { step = BRITISH_CARD, battle = null, used = [] } = {}) {
  const state = setup();
  state.units.fill(0);
  for (const [name, unit] of Object.entries({ Hyderabad: FRESH, Mangalore: FORT, ...units })) state.units[at(name)] = unit;
  for (const card of used) state.british[card] = false;
  return { ...state, step, battle };
}
const inBattle = extra => ({ battle: { from: at('Goa'), to: at('Darwar'), strength: 0 }, ...extra });
const text = (side, card, units, clicks = [], options) => ({
  name: CARDS[side][card], use: 'text', side, card, clicks: clicks.map(at),
  state: position(units, { step: side === 'mysore' ? MYSORE_CARD : BRITISH_CARD, ...options }),
});
const strength = side => ({
  name: CARDS[side][0], use: 'strength', side, card: 0, clicks: [], after: `Adds ${NUMBERS[0]} Strength to the battle`,
  state: position({ Goa: TIRED, Darwar: FORT }, inBattle({ step: side === 'mysore' ? MYSORE_CARD : BRITISH_CARD })),
});
const march = (name, units, after) => ({ name, use: 'march', side: 'british', clicks: [at('Goa'), at('Darwar')], state: position(units, { step: MARCH }), after });
// the hand on show is the loser's, which discards
const battle = (name, loser, units, before, after) => ({ name, use: 'pass', side: 'british', hand: loser, clicks: [], state: position(units, inBattle()), before, after });

const DEMOS = {
  move: [
    march('Move', { Goa: FRESH }, 'The army is now Tired'),
    march('Start a battle', { Goa: FRESH, Darwar: FORT }, 'The army stays, and Mysore may play a card'),
  ],
  uses: [
    { ...text('british', 1, {}, ['Goa']), name: 'Card text' },
    { name: 'Draw', use: 'draw', side: 'british', card: 0, drawn: 4, clicks: [], state: position({ Goa: TIRED }, { used: [4] }), after: 'Force March is back in hand' },
    { ...strength('british'), name: 'Strength' },
  ],
  battle: [
    battle('British win', 'mysore', { Goa: TIRED, Darwar: FORT }, 'Army 1, forts 0', 'The fort is removed, the army moves in, Mysore discard'),
    battle('Mysore win', 'british', { Goa: TIRED, Darwar: FORT, Chitaldoorg: FORT }, 'Army 1, fort 1, and ties go to Mysore', 'The army does not move, British discard'),
  ],
  british: [
    strength('british'),
    text('british', 1, {}, ['Goa']),
    text('british', 2, { Darwar: FRESH }, ['Darwar', 'Goa']),
    text('british', 3, { Darwar: FORT }, ['Darwar', 'Goa']),
    text('british', 4, { Goa: TIRED }, ['Goa', 'Darwar']),
    text('british', 5, {}, ['Bombay']),
  ],
  mysore: [
    strength('mysore'),
    text('mysore', 1, { Goa: FRESH }, ['Goa']),
    text('mysore', 2, { Darwar: FORT }, ['Goa']),
    text('mysore', 3, { Goa: FRESH }, ['Goa']),
    { ...text('mysore', 4, { Goa: FRESH }), after: 'British lose a random card' },
    text('mysore', 5, { Goa: FORT }, ['Goa', 'Darwar']),
  ],
};

const demo = name => `<div class="demo" data-demo="${name}"></div>`;
const LESSONS = [
  ['The Tiger’s Day', `<div class="rules"><p>4 turn game, each turn is 1 of the 4 Anglo-Mysore Wars</p>
    <p>{army} Armies move once per war, for the British<br>{fort} Forts are normally stationary, for Mysore</p>
    <h3>Victory</h3><p>British win by having {army} in all 5 {key}s<br>Mysore win by lasting 4 turns</p></div>
    <div class="rules theme"><h3>Theme</h3><p>Resistance even when it’s futile<br>Mysore can’t defeat the British<br>But they can resist for however long<br><i>If you only live one day, let it be<br>The Tiger’s Day</i></p></div>`],
  ['Turn sequence', `<div class="rules"><p>British and Mysore draw all 6 cards<br>All British armies become Fresh<br>Play impulses until all armies are Tired</p>
    <h3>Impulse</h3><p>British Tire a Fresh army and may move it<br>Mysore may play a card<br>British may play a card<br>Resolve battles if any</p>
    <p>Only a single army or fort per space<br>*Adjacent refers to a connecting line</p>
    <p class="how">Click a Fresh army, then a glowing space. Rest Tires it where it stands, Pass plays no card</p></div>${demo('move')}`],
  ['Cards can be played for', `<div class="rules"><p>Card text<br>Draw a card of lower number<br>Add Strength = number to unresolved battle</p>
    <p>*Discard means randomly throw a card away<br>*Draw means pick up a used card<br>*Keep all cards face up</p>
    <p class="how">Click a card, then a glowing space or a used card. Click its number for Strength. Escape puts it back</p></div>${demo('uses')}`],
  ['Battles', `<div class="rules"><p>When an army moves into a fort, it remains at its starting point until the end of the impulse</p>
    <p>Strength = 1 per adjacent fort or army + number if card<br>Adjacency counted on defending fort<br>Higher Strength wins, ties go to Mysore</p>
    <p>If army loses, it does not move<br>If fort loses, remove it and army moves in<br>Losing player must discard</p>
    <p>*Moving out cancels battle<br>*Never move into existing defender</p></div>${demo('battle')}`],
  ['British cards', `<div class="rules"><p>*Coast refers to spaces that touch the ocean<br>*Move to adjacent unless specified<br>*Cannot deploy on occupied space</p><p class="how">Choose a card to watch it played</p></div>${demo('british')}`],
  ['Mysore cards', `<div class="rules"><p>*Fort can never move into army<br>*Sea Trade can go to any empty space</p><p class="how">Choose a card to watch it played</p></div>${demo('mysore')}`],
];

export function makeTutorial(body) {
  body.innerHTML = LESSONS.map(([title, html]) => `<section class="lesson" data-title="${title}" hidden>${withPieces(html)}</section>`).join('');
  const lessons = [...body.children];
  let timer = null;

  for (const host of body.querySelectorAll('[data-demo]')) {
    const plays = DEMOS[host.dataset.demo];
    host.innerHTML = `<div class="choices">${plays.map(({ name }, i) => `<button data-choice="${i}">${name}</button>`).join('')}</div>
      <div class="stage"></div><p class="caption" aria-live="polite"></p>
      <div class="controls"><button data-do="pause">Pause</button><button data-do="replay">Replay</button></div>`;
    host.addEventListener('click', ({ target }) => {
      if (target.dataset.choice) watch(host, Number(target.dataset.choice));
      if (target.dataset.do === 'replay') watch(host, Number(host.dataset.chosen));
      if (target.dataset.do === 'pause') clearTimeout(timer);
    });
  }

  function watch(host, chosen) {
    clearTimeout(timer);
    host.dataset.chosen = chosen;
    host.querySelectorAll('[data-choice]').forEach((button, i) => button.setAttribute('aria-pressed', i === chosen));
    const { state, side, use, card, drawn, clicks, before, after, hand: shown = side } = DEMOS[host.dataset.demo][chosen];
    const moves = legalMoves(state);
    const move = moves.find(m => m.use === use && m.card === card && m.drawn === drawn && String(m.clicks) === String(clicks));

    const stage = host.querySelector('.stage');
    const board = makeBoard();
    const hand = makeHand(shown);
    const pointer = document.createElement('span');
    pointer.className = 'pointer';
    stage.replaceChildren(board.svg, hand.el, pointer);
    stage.inert = true;
    board.focus([...new Set([...clicks, at('Goa'), at('Darwar'), ...(state.units[at('Chitaldoorg')] ? [at('Chitaldoorg')] : [])])]);
    // only the cards in play, or the hand a random discard comes from
    const inPlay = i => use === 'pass' || i === card || i === drawn;
    hand.el.hidden = use === 'march';
    CARDS[side].forEach((_, i) => { hand.card(i).hidden = !inPlay(i); });
    hand.el.classList.toggle('all', use === 'pass');

    const selection = { card: card ?? null, picked: [] };
    const frames = [];
    if (use === 'pass') frames.push([before, null], ['Pass to resolve the battle', null]);
    if (use === 'strength') frames.push(['Click the number', hand.card(card).querySelector('.seal')]);
    if (use === 'text' || use === 'draw') frames.push([`Click ${CARDS[side][card]}`, hand.card(card)]);
    if (use === 'draw') frames.push(['Click the used card', hand.card(drawn), { drawable: new Set([drawn]), selected: card }]);
    clicks.forEach((space, i) => frames.push([
      `Click ${SPACES[space]}`, board.space(space),
      { picked: clicks.slice(0, i), selected: card, targets: use === 'march' && i === 0 ? new Set() : targets(moves, { ...selection, picked: clicks.slice(0, i) }) },
    ]));
    frames.push([after ?? 'The card is used', null, { over: true }]);

    const show = i => {
      const [caption, target, marks = {}] = frames[i];
      const now = marks.over ? discardAtRandom(play(state, move)) : state;
      board.draw(now, marks);
      hand.draw(now[shown], marks);
      host.querySelector('.caption').textContent = caption;
      pointer.hidden = !target;
      if (target) {
        const [spot, frame] = [target.getBoundingClientRect(), stage.getBoundingClientRect()];
        const isSpace = target.closest('.space');
        pointer.style.left = `${spot.left - frame.left + spot.width / 2}px`;
        pointer.style.top = `${spot.top - frame.top + spot.height * (isSpace ? 0.62 : 0.5)}px`;
      }
      if (i + 1 < frames.length) timer = setTimeout(show, STEP_MS, i + 1);
    };
    show(0);
  }

  return {
    count: lessons.length,
    title: i => lessons[i].dataset.title,
    show(i) {
      clearTimeout(timer);
      lessons.forEach((lesson, j) => { lesson.hidden = i !== j; });
      const host = lessons[i]?.querySelector('[data-demo]');
      if (host) watch(host, 0);
    },
  };
}
