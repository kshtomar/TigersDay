import { SIDES, setup, legalMoves, play, discardAtRandom, winner, sideToMove, other, save, load, describe, MOVES } from './game/rules.js';
import * as pick from './game/selection.js';
import { makeBoard } from './game/board.js';
import { makeHand } from './game/cards.js';
import { makeHints } from './game/hints.js';
import { makeTutorial } from './game/tutorial.js';
import { Searcher } from './game/searcher.js';
import { Room } from './game/online.js';

const $ = id => document.getElementById(id);
const TITLE_MS = 3000;
// long enough to see each move land
const BOT_PAUSE_MS = { bot: 250, watch: 600 };
const WARS = [['First War', '1767–1769'], ['Second War', '1780–1784'], ['Third War', '1790–1792'], ['Fourth War', '1798–1799']];
const VICTORY = { british: 'Army in all 5 keys', mysore: '4th war ended' };
const NAMES = { british: 'British', mysore: 'Mysore' };

// The game, and what the page adds to it
const game = { state: setup(), resigned: null, mode: 'bot', me: 'british', sims: 400 };
let selection = null;
let preview = null;
let titleTimer = null;
let botTimer = null;

const winnerNow = () => game.resigned ? other(game.resigned) : winner(game.state);
const moves = () => winnerNow() ? [] : legalMoves(game.state);
const PLAYERS = {
  bot: side => side === game.me ? 'me' : 'bot',
  shared: () => 'me',
  online: side => side === game.me ? 'me' : 'friend',
  watch: () => 'bot',
};
const player = () => PLAYERS[game.mode](sideToMove(game.state));
const paused = () => titleTimer !== null || $('guide').open;
const isMyTurn = () => !paused() && !winnerNow() && player() === 'me';

// The page

const board = makeBoard();
$('map').prepend(board.svg);
const hands = Object.fromEntries(SIDES.map(side => [side, makeHand(side)]));
for (const side of SIDES) $(`${side}-hand`).prepend(hands[side].el);

function draw() {
  const state = preview?.state ?? game.state;
  const legal = isMyTurn() && !preview ? moves() : [];
  const marks = preview ? {} : { picked: selection?.picked, targets: pick.targets(legal, selection) };
  board.draw(state, marks);
  document.body.dataset.toMove = sideToMove(state);
  document.body.classList.toggle('previewing', Boolean(preview));
  for (const side of SIDES) {
    const mine = selection && !preview && sideToMove(state) === side;
    hands[side].draw(state[side], {
      selected: mine ? selection.card : undefined,
      drawable: new Set(mine ? pick.draws(legal, selection).map(move => move.drawn) : []),
      owed: preview?.owed?.[side],
    });
  }
  drawTrack(state, preview ? winner(state) : winnerNow());
  $('rest').hidden = !pick.rest(legal, selection);
  $('pass').hidden = selection?.card != null || !legal.some(move => move.use === 'pass');
  drawLog();
}

const PRINTED = ['British Tire a Fresh army and may move it', 'Mysore may play a card', 'British may play a card'];
const NOW = ['<b>British</b> to move an army', '<b>Mysore</b> to play a card', '<b>British</b> to play a card'];
function drawTrack(state, won) {
  [...$('wars').children].forEach((war, i) => {
    war.classList.toggle('done', i + 1 < state.war);
    war.classList.toggle('now', i + 1 === state.war);
  });
  $('war-name').textContent = WARS[state.war - 1].join(', ');
  [...$('impulse').children].forEach((line, i) => {
    const now = i === state.step;
    line.classList.toggle('now', now);
    if (i < NOW.length) line.innerHTML = now ? NOW[i] : PRINTED[i];
    else line.classList.toggle('pending', state.battle !== null);
  });
  $('track').classList.toggle('over', Boolean(won));
  if (!won) return;
  $('outcome').dataset.side = won;
  $('outcome').innerHTML = `<strong>${NAMES[won]} victory</strong>${game.resigned && !preview ? `${NAMES[game.resigned]} resigned` : VICTORY[won]}`;
}

function drawLog() {
  if (!$('show-log').checked) return;
  const legal = moves();
  $('log-count').textContent = legal.length;
  $('log-moves').innerHTML = legal.map(move => `<li><button data-move="${move.id}">${describe(move)}</button></li>`).join('');
}

// A title covers the page while it shows, and the game waits
function showTitle(name, detail, side = '') {
  clearTimeout(titleTimer);
  const title = $('title-card');
  title.innerHTML = `<h2>${name}</h2><p>${detail}</p>`;
  title.dataset.side = side;
  title.hidden = false;
  title.style.animation = 'none';
  title.getBoundingClientRect();
  title.style.animation = '';
  titleTimer = setTimeout(() => {
    hideTitle();
    draw();
    wakeBot();
  }, TITLE_MS);
}
function hideTitle() {
  clearTimeout(titleTimer);
  titleTimer = null;
  $('title-card').hidden = true;
}

// Playing

const bot = new Searcher(`${ALPHATIGER.version}-${ALPHATIGER.released}`);
const hintSearcher = new Searcher(`${ALPHATIGER.version}-${ALPHATIGER.released}`);
const hints = makeHints($('hints'), {
  searcher: hintSearcher,
  onPreview: shown => {
    if (!shown && !preview) return;
    preview = shown;
    draw();
  },
  onForecast: (forecast, filter) => board.drawPies(forecast, filter),
});
hints.onCopy = state => navigator.clipboard.writeText(save(state));

// Puts a position on the table. announce: say which war it is if it is a new one, or the first
function show(state, { announce = 'new', resigned = null } = {}) {
  const [warBefore, wonBefore] = [game.state.war, winnerNow()];
  stopBot();
  Object.assign(game, { state, resigned });
  selection = null;
  preview = null;
  const won = winnerNow();
  if (won && won !== wonBefore) showTitle(`${NAMES[won]} Victory`, (resigned ? `${NAMES[resigned]} resigned` : VICTORY[won]).toUpperCase(), won);
  else if (announce === 'none') hideTitle();
  else if (!won && !$('guide').open && (announce === 'first' || state.war > warBefore)) showTitle(...WARS[state.war - 1]);
  draw();
  startHints();
  wakeBot();
}

const startHints = () => $('show-hints').checked && hints.start(game.state, game.sims);

function stopBot() {
  clearTimeout(botTimer);
  bot.stop();
  $('track').classList.remove('thinking');
}

function wakeBot() {
  clearTimeout(botTimer);
  if (paused() || winnerNow() || player() !== 'bot') return;
  botTimer = setTimeout(() => {
    $('track').classList.add('thinking');
    bot.start(game.state, game.sims, ({ done, best }) => {
      if (done) show(discardAtRandom(play(game.state, MOVES[best])));
    });
  }, BOT_PAUSE_MS[game.mode]);
}

function makeMove(move) {
  setDrawer('');
  const next = discardAtRandom(play(game.state, move));
  room.send({ type: 'move', state: save(next) });
  show(next);
}

function newGame() {
  hideTitle();
  show(setup(), { announce: 'first' });
}

function resign(side) {
  show(game.state, { resigned: side });
}

function act({ move, selection: next }) {
  if (move) {
    makeMove(move);
    return;
  }
  selection = next;
  draw();
}

board.svg.addEventListener('click', ({ target }) => {
  const slice = target.closest('.pies [data-unit]');
  if (slice) {
    hints.filter(Number(slice.dataset.space), Number(slice.dataset.unit));
    return;
  }
  const space = target.closest('.space');
  if (space && isMyTurn()) act(pick.clickSpace(moves(), selection, Number(space.dataset.space)));
});
board.svg.addEventListener('keydown', event => {
  if (event.key !== 'Enter' && event.key !== ' ') return;
  event.preventDefault();
  event.target.dispatchEvent(new MouseEvent('click', { bubbles: true }));
});
for (const side of SIDES) {
  hands[side].el.addEventListener('click', ({ target }) => {
    if (!target.closest('.card') || !isMyTurn()) return;
    const card = Number(target.closest('.card').dataset.card);
    if (target.closest('.seal')) {
      const move = pick.clickSeal(moves(), side, card);
      if (move) makeMove(move);
      return;
    }
    act(pick.clickCard(moves(), selection, side, card, game.state[side][card]));
    // the map holds the targets, so uncover it
    if (pick.targets(moves(), selection).size) setDrawer('');
  });
}
$('rest').onclick = () => makeMove(pick.rest(moves(), selection));
$('pass').onclick = () => makeMove(moves().find(move => move.use === 'pass'));
$('resign').onclick = () => {
  if (winnerNow() || !confirm('Resign this game?')) return;
  const side = game.mode === 'shared' ? sideToMove(game.state) : game.me;
  room.send({ type: 'resign', side });
  resign(side);
};
$('log-moves').onclick = ({ target }) => {
  if (target.dataset.move && isMyTurn()) makeMove(MOVES[target.dataset.move]);
};

// Drawers hold the hands on small screens

function setDrawer(side) {
  document.body.dataset.drawer = side;
}
for (const side of SIDES) $(`${side}-tab`).onclick = () => setDrawer(side);
document.addEventListener('click', event => {
  if (!event.composedPath().some(el => el.matches?.('.hand-area, .tab'))) setDrawer('');
});
document.addEventListener('keydown', ({ key }) => {
  if (key !== 'Escape' || $('settings').matches(':popover-open') || $('guide').open) return;
  setDrawer('');
  selection = null;
  draw();
});

// Online play. A sync sets up my friend's whole table, a move only continues the game

const room = new Room({
  onStatus(status, code) {
    $('room-status').textContent = status;
    if (code) $('room-code').textContent = code;
    $('room-made').hidden = !['hosting', 'connected'].includes(status) || !$('room-code').textContent;
    if (status === 'connected') $('settings').hidePopover();
  },
  onGuest: () => sync('none'),
  onMessage(message) {
    switch (message.type) {
      case 'sync':
        setSide(message.side);
        show(load(message.state), { announce: message.announce, resigned: message.resigned });
        break;
      case 'move':
        // a move that crossed with a resignation comes too late
        if (!game.resigned) show(load(message.state));
        break;
      case 'resign': resign(message.side); break;
    }
  },
});
function sync(announce) {
  room.send({ type: 'sync', side: other(game.me), state: save(game.state), resigned: game.resigned, announce });
}
$('host').onclick = () => room.host();
$('join').onsubmit = event => {
  event.preventDefault();
  $('room-code').textContent = '';
  room.join($('join-code').value);
};
$('copy-code').onclick = () => navigator.clipboard.writeText($('room-code').textContent);

// Settings

function setSide(side) {
  game.me = side;
  for (const button of $('side').querySelectorAll('button')) button.setAttribute('aria-pressed', button.value === side);
}
function setMode(mode) {
  game.mode = mode;
  $('online').hidden = mode !== 'online';
  $('side').hidden = mode === 'shared' || mode === 'watch';
  room.leave();
  newGame();
}
$('mode').onchange = ({ target }) => setMode(target.value);
$('side').onclick = ({ target }) => {
  if (!target.value) return;
  setSide(target.value);
  newGame();
  sync('first');
};
// the slider runs from 400 to a million sims, each step the same factor, to two figures
function setSims(position) {
  game.sims = Number((400 * 2500 ** (position / 100)).toPrecision(2));
  const [size, unit] = game.sims >= 1e6 ? [1e6, 'M'] : game.sims >= 1e3 ? [1e3, 'K'] : [1, ''];
  $('sims-label').textContent = `${game.sims / size}${unit} sims`;
}
$('sims').oninput = ({ target }) => setSims(target.value);
$('show-hints').onchange = ({ target }) => {
  $('hints').hidden = !target.checked;
  if (target.checked) startHints();
  else hints.stop();
};
$('show-log').onchange = ({ target }) => {
  $('log').hidden = !target.checked;
  drawLog();
};
$('copy-game').onclick = () => {
  navigator.clipboard.writeText(save(game.state));
  $('settings').hidePopover();
};
$('reset').onclick = () => {
  newGame();
  sync('first');
  $('settings').hidePopover();
};
$('load').onsubmit = event => {
  event.preventDefault();
  if (!$('saved').value.trim()) return;
  show(load($('saved').value.trim()), { announce: 'none' });
  sync('none');
  $('settings').hidePopover();
};

// Setup and tutorial share one dialog. lesson: which is open, or null for setup

const guide = $('guide');
const tutorial = makeTutorial($('lessons'));
let lesson = null;
let begun = false;

function openLesson(i) {
  lesson = i;
  if (!guide.open) guide.showModal();
  const teaching = lesson !== null;
  $('setup').hidden = $('setup-buttons').hidden = teaching;
  $('lesson-buttons').hidden = !teaching;
  $('guide-title').textContent = teaching ? tutorial.title(lesson) : 'The Tiger’s Day';
  $('lesson-count').textContent = teaching ? `${lesson + 1} / ${tutorial.count}` : '';
  $('back').disabled = lesson === 0;
  $('next').textContent = lesson === tutorial.count - 1 ? 'Done' : 'Next';
  tutorial.show(lesson);
  guide.scrollTop = 0;
}
function leaveTutorial() {
  if (lesson === null) return;
  openLesson(null);
  if (begun) closeGuide();
}
function closeGuide() {
  guide.close();
  draw();
  wakeBot();
}
function openTutorial() {
  clearTimeout(botTimer);
  $('settings').hidePopover();
  openLesson(0);
}
$('open-tutorial').onclick = $('setup-tutorial').onclick = openTutorial;
$('skip').onclick = leaveTutorial;
$('back').onclick = () => openLesson(lesson - 1);
$('next').onclick = () => lesson === tutorial.count - 1 ? leaveTutorial() : openLesson(lesson + 1);
guide.oncancel = event => {
  event.preventDefault();
  leaveTutorial();
};
$('begin').onclick = () => {
  begun = true;
  $('settings').prepend($('play-options'));
  guide.close();
  newGame();
};

// The tab icon, a fort in a key, is outside the page's styles
const color = name => encodeURIComponent(getComputedStyle(document.documentElement).getPropertyValue(name));
$('icon').href = `data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'><path fill='${color('--ink')}' d='M0 0h32v32H0z'/><path fill='${color('--mysore')}' d='M16 3l13 13-13 13L3 16z'/></svg>`;

// The browser may have kept the controls from last time
const released = new Date(ALPHATIGER.released).toLocaleDateString('en-US', { dateStyle: 'long', timeZone: 'UTC' });
$('model').textContent = `AlphaTiger ${ALPHATIGER.version}, released ${released}, estimated Elo ${ALPHATIGER.estimated_elo.toLocaleString()}`;
openLesson(null);
setSims($('sims').value);
$('hints').hidden = !$('show-hints').checked;
$('log').hidden = !$('show-log').checked;
setMode($('mode').value);
