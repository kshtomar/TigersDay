// Who is ahead, the bot's favorite lines, and the forecast of the board
import { MOVES, play } from './rules.js';
import { DIE } from './cards.js';

const COPIED_MS = 1000;
const signed = score => (score > 0 ? '+' : '') + score.toFixed(2);
const range = n => Array.from({ length: n }, (_, i) => i);

// onPreview shows a position in place of the game, or null for the game itself
export function makeHints(el, { searcher, onPreview, onForecast }) {
  // rows are filled in place, so a click lands even while the search updates them
  el.querySelector('.lines').innerHTML = range(3).map(line => `<li data-line="${line}" hidden>
    <output></output><span class="steps">${range(6).map(step => `<button data-step="${step}"></button>`).join('')}<span class="owed"></span></span><small></small></li>`).join('');
  el.querySelector('.ahead-steps').innerHTML = range(7).map(step => `<button data-ahead="${step}">${step || 'Now'}</button>`).join('');
  const rows = [...el.querySelectorAll('.lines li')];
  const aheads = [...el.querySelectorAll('[data-ahead]')];

  let from = null;
  let lines = [];
  let hovered = null;
  let step = 0;
  let filters = {};
  let latest = null;

  const position = ({ line, step: at }) => lines[line].steps.slice(0, at + 1).reduce((state, { id }) => play(state, MOVES[id]), from);

  function preview() {
    const line = lines[hovered?.line];
    const at = Math.min(hovered?.step, (line?.steps.length ?? 0) - 1);
    rows.forEach((row, i) => row.querySelectorAll('[data-step]').forEach((button, j) =>
      button.classList.toggle('shown', Boolean(line) && i === hovered.line && j <= at)));
    onPreview(line ? { state: position({ line: hovered.line, step: at }), owed: at === line.steps.length - 1 ? line.owed : null } : null);
  }

  function drawLines() {
    rows.forEach((row, i) => {
      const line = lines[i];
      row.hidden = !line;
      if (!line) return;
      const output = row.querySelector('output');
      output.textContent = signed(line.score);
      output.dataset.side = line.score > 0.05 ? 'british' : line.score < -0.05 ? 'mysore' : '';
      row.querySelectorAll('[data-step]').forEach((button, j) => {
        button.hidden = !line.steps[j];
        if (!button.classList.contains('copied')) button.textContent = line.steps[j]?.name ?? '';
      });
      row.querySelector('.owed').innerHTML = ['british', 'mysore'].map(side => `<i class="${side}">${DIE.repeat(line.owed[side])}</i>`).join('');
      row.querySelector('small').textContent = `${line.visits.toLocaleString()} visits`;
    });
    if (hovered) preview();
  }

  function drawForecast() {
    const shown = step > 0 && latest?.sims ? latest : null;
    aheads.forEach((button, i) => {
      button.disabled = i > (latest?.deepest ?? 0);
      button.setAttribute('aria-pressed', i === step);
      button.classList.toggle('filtered', Boolean(filters[i]));
    });
    el.querySelector('.forecast small').textContent = shown ? `${shown.sims.toLocaleString()} sims` : '';
    onForecast(shown, filters[step]);
  }

  function look() {
    searcher.look({ step, filters });
  }

  const linesEl = el.querySelector('.lines');
  linesEl.addEventListener('mouseover', ({ target }) => {
    const row = target.closest('[data-line]');
    const button = target.closest('[data-step], .owed');
    hovered = row && button ? { line: Number(row.dataset.line), step: Number(button.dataset.step ?? Infinity) } : null;
    preview();
  });
  linesEl.addEventListener('mouseleave', () => {
    hovered = null;
    preview();
  });
  linesEl.addEventListener('click', ({ target }) => {
    const button = target.closest('[data-step]');
    if (!button) return;
    api.onCopy(position({ line: Number(button.closest('[data-line]').dataset.line), step: Number(button.dataset.step) }));
    button.textContent = 'copied';
    button.classList.add('copied');
    setTimeout(() => {
      button.classList.remove('copied');
      drawLines();
    }, COPIED_MS);
  });
  el.querySelector('.ahead-steps').addEventListener('click', ({ target }) => {
    if (!target.dataset.ahead) return;
    step = Number(target.dataset.ahead);
    look();
  });

  const api = {
    onCopy: null,
    start(state, sims) {
      [from, lines, latest, filters] = [state, [], null, {}];
      drawLines();
      if (hovered) preview();
      drawForecast();
      look();
      searcher.start(state, sims, report => {
        if (report.lines) {
          const share = (1 + report.score) / 2;
          el.querySelector('.bar').style.setProperty('--share', `${100 * share}%`);
          el.querySelector('.bar output').textContent = signed(report.score);
          lines = report.lines;
          drawLines();
        }
        latest = report.forecast;
        step = Math.min(step, latest.deepest);
        drawForecast();
      });
    },
    stop() {
      searcher.stop();
      [lines, latest, hovered, filters, step] = [[], null, null, {}, 0];
      drawLines();
      preview();
      drawForecast();
    },
    // Keeps only the futures where a space holds a unit, or lets them all back
    filter(space, unit) {
      const same = filters[step]?.space === space && filters[step].unit === unit;
      const { [step]: _, ...rest } = filters;
      filters = same ? rest : { ...rest, [step]: { space, unit } };
      look();
    },
  };
  return api;
}
