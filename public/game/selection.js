// What a click means: a selection is a card or null, and the spaces picked so far
const startsWith = (clicks, picked) => picked.every((space, i) => clicks[i] === space);

// Moves the selection can still become
const reachable = (moves, { card, picked }) => moves.filter(move =>
  (card === null ? move.use === 'march' : move.use === 'text' && move.card === card) &&
  move.clicks.length > picked.length && startsWith(move.clicks, picked));

export const targets = (moves, selection) =>
  new Set(selection ? reachable(moves, selection).map(move => move.clicks[selection.picked.length]) : []);

export const draws = (moves, selection) =>
  moves.filter(move => move.use === 'draw' && move.card === selection?.card);

export const rest = (moves, selection) =>
  selection?.card === null && moves.find(move => move.use === 'rest' && move.clicks[0] === selection.picked[0]);

// Each click gives { move } to play or { selection } to show
export function clickSpace(moves, selection, space) {
  if (selection?.picked.at(-1) === space) {
    const picked = selection.picked.slice(0, -1);
    return { selection: selection.card === null ? null : { ...selection, picked } };
  }
  if (targets(moves, selection).has(space)) {
    const picked = [...selection.picked, space];
    const move = reachable(moves, selection).find(({ clicks }) => clicks.length === picked.length && startsWith(clicks, picked));
    return move ? { move } : { selection: { ...selection, picked } };
  }
  if (selection?.card != null) return { selection };
  const canRest = moves.some(move => move.use === 'rest' && move.clicks[0] === space);
  return { selection: canRest ? { card: null, picked: [space] } : selection };
}

export function clickCard(moves, selection, side, card, held) {
  if (!held) {
    const move = draws(moves, selection).find(({ side: owner, drawn }) => owner === side && drawn === card);
    return move ? { move } : { selection };
  }
  if (selection?.card === card) return { selection: null };
  const plays = moves.filter(move => move.side === side && move.card === card && (move.use === 'text' || move.use === 'draw'));
  if (!plays.length) return { selection };
  // a card without a target plays at once
  const [only] = plays.filter(move => move.use === 'text');
  if (only && !only.clicks.length) return { move: only };
  return { selection: { card, picked: [] } };
}

export const clickSeal = (moves, side, card) =>
  moves.find(move => move.use === 'strength' && move.side === side && move.card === card);
