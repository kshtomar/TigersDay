// Replays games recorded by test_public.py through the browser engine, printing each mismatch
const fs = require('fs');
const vm = require('vm');

const context = { Math };
context.self = context.window = context;
vm.createContext(context);
for (const file of ['constants.js', 'state.js', 'engine.js', 'updater.js', 'replay.js']) {
  vm.runInContext(fs.readFileSync(`${__dirname}/../public/game/${file}`, 'utf8'), context, { filename: file });
}
const { GameState, Engine, Updater, Replay } = context;

const mismatches = [];
const check = (what, game, step, js, py) => {
  if (js !== py) mismatches.push(`${what} in game ${game} step ${step}: js ${js}, python ${py}`);
};
const bits = mask => Array.from(mask, legal => legal ? '1' : '0').join('');

JSON.parse(fs.readFileSync(0)).forEach((game, g) => {
  let state = new GameState();
  state.default_setup();
  game.forEach((step, i) => {
    check('state', g, i, state.toString(), step.state);
    check('winner', g, i, Updater.getStateWinner(state), step.winner);
    const mask = Engine.getLegalMoves(state);
    check('legal moves', g, i, bits(mask), step.mask);
    if (step.winner) return;
    // the page lists one entry per legal move
    check('move list', g, i, Engine.legalMovesDict(mask).length, step.mask.split('1').length - 1);
    check('notation', g, i, Replay.notateMove(state, step.move), step.notation);
    state = Updater.getNextState(state, step.move);
    check('next state', g, i, state.toString(), step.next);
    for (const [count, pick] of step.luck) {
      const outcomes = Updater.getLuckOutcomes(state);
      check('luck outcomes', g, i, outcomes.length, count);
      state = outcomes[pick];
    }
    // saved games and online play send positions as strings
    check('string round trip', g, i, GameState.read_str(state.toString()).toString(), state.toString());
  });
});
console.log(JSON.stringify(mismatches.slice(0, 10)));
