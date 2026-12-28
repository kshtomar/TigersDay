// Replays games recorded by test_public.py through the browser rules, printing each mismatch
import { readFileSync } from 'node:fs';
import { setup, legalMoves, play, discards, winner, save, load, notate, MOVES } from '../public/game/rules.js';

const SCORE = { british: 1, mysore: -1, null: 0 };
const mismatches = [];
const check = (what, game, step, js, py) => {
  if (js !== py) mismatches.push(`${what} in game ${game} step ${step}: js ${js}, python ${py}`);
};

JSON.parse(readFileSync(0)).forEach((game, g) => {
  let state = setup();
  game.forEach((step, i) => {
    check('state', g, i, save(state), step.state);
    check('winner', g, i, SCORE[winner(state)], step.winner);
    const legal = new Set(legalMoves(state).map(move => move.id));
    check('legal moves', g, i, MOVES.map(move => legal.has(move.id) ? '1' : '0').join(''), step.mask);
    if (step.winner) return;
    check('notation', g, i, notate(state, MOVES[step.move]), step.notation);
    state = play(state, MOVES[step.move]);
    check('next state', g, i, save(state), step.next);
    for (const [count, pick] of step.luck) {
      const ways = discards(state);
      check('discards', g, i, ways.length, count);
      state = ways[pick];
    }
    // saved games and online play send positions as strings
    check('string round trip', g, i, save(load(save(state))), save(state));
  });
});
console.log(JSON.stringify(mismatches.slice(0, 10)));
