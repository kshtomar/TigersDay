// The printed board: positions are in the points of the original page
import { LAND, COAST, ROADS } from './map.js';
import { SPACES, EMPTY, FRESH, TIRED, FORT, isKey, battleStrength } from './rules.js';

// each space, then the middle of its name's baseline
const PLACES = [
  [54.7, 42.6, 54.7, 20.4], [341.4, 47.1, 341.4, 25], [408.3, 180.3, 408.2, 158.4], [201.2, 259.3, 200.3, 237.9], [260.5, 345.2, 260.5, 322.6],
  [155.5, 63.9, 155.1, 45.5], [245.9, 110.1, 246.3, 90], [469.3, 85.7, 468.6, 67], [77.7, 123.1, 77.7, 104], [153.6, 123, 154.8, 104],
  [317, 125.8, 316.7, 107], [197.4, 176.3, 197.4, 157], [119.5, 203.9, 119.5, 185.5], [262.5, 210.4, 261.4, 191.5], [333.3, 202.5, 333.3, 183.5],
  [172.3, 326.6, 171.3, 308], [423.2, 268.9, 423.2, 250], [313.2, 280.2, 312.9, 261.5], [368.6, 344.1, 368.4, 325.5], [237.5, 423.9, 236.6, 404.5],
  [320.4, 395, 319.5, 376], [325, 469.1, 324.8, 450.5], [257.8, 515.7, 257.8, 497], [407.8, 481, 407.6, 462.5], [222.3, 32.8, 222.7, 13.6],
];
const UNIT_NAMES = { [EMPTY]: 'empty', [FRESH]: 'Fresh army', [TIRED]: 'Tired army', [FORT]: 'fort' };
const PIE = 15;

// land and Ceylon run on past the page edge, for windows that show more than the print
const GROUND = `<path class="land" d="${LAND}"/><path class="land" d="M50.5,2L46,-400H900L552,2ZM402.6,538V900H494.8V538Z"/><path class="coast" d="${COAST}M50.5,0L46,-400M552.3,0L900,-400M402.6,540V900M494.9,540V900"/>`;
const ARMY = '<g class="army"><rect x="-10" y="-10" width="20" height="20"/><path d="M-7,7L7,-7"/></g>';
const FORT_PIECE = '<path class="fort" d="M0,-14L14,0L0,14L-14,0Z"/>';

function spaceSVG(name, i) {
  const [x, y, labelX, labelY] = PLACES[i];
  return `<g class="space${isKey(i) ? ' key' : ''}" data-space="${i}" transform="translate(${x},${y})" role="button">
    <circle class="reach" r="19"/>
    <circle class="glow" r="${isKey(i) ? 22 : 17}"/>
    ${isKey(i) ? '<rect class="spot" x="-14.55" y="-14.55" width="29.1" height="29.1"/>' : '<circle class="spot" r="7.2"/>'}
    ${ARMY}${FORT_PIECE}
    <text x="${labelX - x}" y="${labelY - y}">${isKey(i) ? name.toUpperCase() : name}</text>
  </g>`;
}

const slice = (from, to) => {
  if (to - from > 0.9999) return `M0,${-PIE}A${PIE},${PIE} 0 1 1 0,${PIE}A${PIE},${PIE} 0 1 1 0,${-PIE}Z`;
  const at = turn => `${PIE * Math.sin(2 * Math.PI * turn)},${-PIE * Math.cos(2 * Math.PI * turn)}`;
  return `M0,0L${at(from)}A${PIE},${PIE} 0 ${to - from > 0.5 ? 1 : 0} 1 ${at(to)}Z`;
};

export function makeBoard() {
  const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
  svg.setAttribute('viewBox', '0 0 589.4 540');
  svg.classList.add('board');
  svg.innerHTML = `${GROUND}<path class="roads" d="${ROADS}"/>
    <g class="spaces">${SPACES.map(spaceSVG).join('')}</g>
    <g class="battle"><path d="M-18,-18L18,18M18,-18L-18,18M-19,9L-9,19M19,9L9,19"/><circle r="12"/><text y="5.5"></text></g>
    <g class="pies">${PLACES.map(([x, y], i) => `<g transform="translate(${x},${y})">
      ${[FRESH, TIRED, FORT, EMPTY].map(unit => `<path data-space="${i}" data-unit="${unit}"><title></title></path>`).join('')}
      <path class="lock" d="M-5,0H5V8H-5ZM-3,0V-3A3,3 0 0 1 3,-3V0"/></g>`).join('')}</g>`;
  const spaces = [...svg.querySelectorAll('.space')];
  const battle = svg.querySelector('.battle');
  const pies = [...svg.querySelectorAll('.pies > g')];

  return {
    svg,
    space: i => spaces[i],
    // Zooms in on some spaces
    focus(shown) {
      const [xs, ys] = [0, 1].map(axis => shown.map(i => PLACES[i][axis]));
      const [x, y] = [Math.min(...xs) - 55, Math.min(...ys) - 45];
      svg.setAttribute('viewBox', `${x} ${y} ${Math.max(...xs) - x + 55} ${Math.max(...ys) - y + 35}`);
    },
    draw(state, { picked = [], targets = new Set() } = {}) {
      spaces.forEach((el, i) => {
        el.dataset.unit = state.units[i];
        el.classList.toggle('picked', picked.at(-1) === i);
        el.classList.toggle('target', targets.has(i));
        el.setAttribute('aria-label', `${SPACES[i]}, ${UNIT_NAMES[state.units[i]]}${targets.has(i) ? ', can be chosen' : ''}`);
        if (targets.has(i) || state.units[i] === FRESH) el.setAttribute('tabindex', 0);
        else el.removeAttribute('tabindex');
      });
      battle.style.display = state.battle ? '' : 'none';
      if (!state.battle) return;
      const strength = battleStrength(state);
      const [[ax, ay], [bx, by]] = [PLACES[state.battle.from], PLACES[state.battle.to]];
      battle.setAttribute('transform', `translate(${(ax + bx) / 2},${(ay + by) / 2})`);
      battle.dataset.side = strength > 0 ? 'british' : 'mysore';
      battle.querySelector('text').textContent = Math.abs(strength);
    },
    // Pies of how often each space holds each unit, or none
    drawPies(forecast, filter) {
      svg.classList.toggle('forecasting', Boolean(forecast));
      if (!forecast) return;
      pies.forEach((pie, i) => {
        const counts = forecast.counts[i];
        let from = 0;
        for (const path of pie.querySelectorAll('[data-unit]')) {
          const share = counts[path.dataset.unit] / forecast.sims;
          path.setAttribute('d', share ? slice(from, from + share) : '');
          path.firstElementChild.textContent = `${SPACES[i]}: ${UNIT_NAMES[path.dataset.unit]} ${Math.round(100 * share)}%`;
          from += share;
        }
        pie.classList.toggle('locked', filter?.space === i);
      });
    },
  };
}
