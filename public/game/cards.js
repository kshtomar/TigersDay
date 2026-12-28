// The printed cards
import { CARDS, NUMBERS } from './rules.js';

const PIECES = {
  army: '<i class="glyph army" role="img" aria-label="army"></i>',
  fort: '<i class="glyph fort" role="img" aria-label="fort"></i>',
  key: '<i class="glyph key" aria-hidden="true"></i> key',
};
const TEXT = {
  'Highlanders': 'Deploy a Fresh {army} on Coast',
  'Royal Navy': 'Move an {army} to any Coast',
  'Divide and Rule': 'Move a {fort} not in a {key}',
  'Force March': 'Move a Tired {army}',
  'Princely States': 'Deploy a Tired {army} in a {key}',
  'Sepoy Mutiny': 'Remove an {army} not in a {key}',
  'French Alliance': 'Deploy a {fort} adjacent to an existing {fort}',
  'Monsoon': 'Flip a Fresh {army} to Tired',
  'Cavalry Raid': '<b class="british-name">British</b> discard',
  'Sea Trade': 'Move a {fort} from Coast to any',
};
export const withPieces = text => text.replace(/{(\w+)}/g, (_, piece) => PIECES[piece]);

export function makeHand(side) {
  const hand = document.createElement('div');
  hand.className = `hand ${side}`;
  hand.innerHTML = CARDS[side].map((name, i) => `
    <article class="card" data-card="${i}">
      <button class="face" aria-label="${name}">
        <span class="banner">${side}</span>
        <strong>${name}</strong>
        <span class="text">${withPieces(TEXT[name] ?? '')}</span>
      </button>
      <button class="seal" title="Add ${NUMBERS[i]} Strength to a battle" aria-label="${name}: add ${NUMBERS[i]} Strength">${NUMBERS[i]}</button>
    </article>`).join('') + '<div class="dice" hidden></div>';
  const cards = [...hand.querySelectorAll('.card')];
  const dice = hand.querySelector('.dice');
  return {
    el: hand,
    card: i => cards[i],
    draw(held, { selected, drawable = new Set(), owed = 0 } = {}) {
      cards.forEach((card, i) => {
        card.classList.toggle('used', !held[i]);
        card.classList.toggle('selected', selected === i);
        card.classList.toggle('drawable', drawable.has(i));
        card.querySelector('.face').setAttribute('aria-pressed', selected === i);
      });
      dice.hidden = !owed;
      dice.innerHTML = DIE.repeat(owed);
    },
  };
}

export const DIE = '<svg class="die" viewBox="0 0 20 20" role="img" aria-label="random discard"><rect x="1" y="1" width="18" height="18" rx="3"/><path d="M6,6h.01M14,6h.01M10,10h.01M6,14h.01M14,14h.01"/></svg>';
