// AlphaTiger: tree search guided by the network, from ai/mcts.py. Runs in its own worker.
import * as ort from 'https://cdn.jsdelivr.net/npm/onnxruntime-web@1.20.1/dist/ort.wasm.min.mjs';
import { MOVES, FORT, encode, legalMoves, play, discards, owesDiscard, winner, sideToMove, notate } from './rules.js';

ort.env.wasm.numThreads = 1;

const LINES = 3;
const LINE_MOVES = 6;
// how long to search between reports, which also lets new requests in
const REPORT_MS = 120;
// exploration grows slowly with visits
const PUCT = 1.25;
const PUCT_VISITS = 800;

const model = ort.InferenceSession.create(new URL(`../alphatiger.onnx${self.location.search}`, import.meta.url).href);

async function predict(state) {
  const session = await model;
  const bits = Float32Array.from(encode(state));
  const out = await session.run({ [session.inputNames[0]]: new ort.Tensor('float32', bits, [1, bits.length]) });
  const [value, logits] = session.outputNames.map(name => out[name].data);
  return { value: value[0], logits };
}

const newNode = state => ({ state, visits: 0, total: 0, moves: null, priors: null, children: null, over: false });
const mean = node => node.total / node.visits;

function pickMove(node) {
  const explore = (PUCT + Math.log((node.visits + PUCT_VISITS) / PUCT_VISITS)) * Math.sqrt(node.visits);
  const sign = sideToMove(node.state) === 'british' ? 1 : -1;
  let [best, bestScore] = [0, -Infinity];
  for (let i = 0; i < node.moves.length; i++) {
    const child = node.children[i];
    // an untried move is taken to be as good as the position
    const score = sign * mean(child?.visits ? child : node) + explore * node.priors[i] / (1 + (child?.visits ?? 0));
    if (score > bestScore) [best, bestScore] = [i, score];
  }
  return node.children[best] ??= newNode(play(node.state, node.moves[best]));
}

// Every discard is equally likely, so take turns from a random start
const pickDiscard = node => node.children[(node.start + node.visits) % node.children.length];

async function simulate(root) {
  const path = [root];
  let node = root;
  while (node.children) {
    node = node.moves ? pickMove(node) : pickDiscard(node);
    if (!node.children && owesDiscard(node.state)) {
      node.children = discards(node.state).map(newNode);
      node.start = Math.floor(Math.random() * node.children.length);
    }
    path.push(node);
  }
  const won = winner(node.state);
  let value;
  if (won) {
    node.over = true;
    value = won === 'british' ? 1 : -1;
  } else {
    value = await expand(node);
  }
  for (const passed of path) {
    passed.visits++;
    passed.total += value;
  }
}

async function expand(node) {
  const { value, logits } = await predict(node.state);
  node.moves = legalMoves(node.state);
  const top = Math.max(...node.moves.map(move => logits[move.id]));
  const weights = node.moves.map(move => Math.exp(logits[move.id] - top));
  const sum = weights.reduce((a, b) => a + b);
  node.priors = Float32Array.from(weights, weight => weight / sum);
  node.children = Array(node.moves.length).fill(null);
  return value;
}

// Tried moves with their positions, the most tried first
const byVisits = node => (node.moves ?? [])
  .map((move, i) => ({ move, child: node.children[i] }))
  .filter(({ child }) => child?.visits)
  .sort((a, b) => b.child.visits - a.child.visits);

// The favorite moves, each followed by the favorite replies until a random discard
function lines(root) {
  return byVisits(root).slice(0, LINES).map(first => {
    const steps = [];
    let [before, next] = [root, first];
    while (next && steps.length < LINE_MOVES) {
      steps.push({ id: next.move.id, name: notate(before.state, next.move) });
      [before, next] = [next.child, byVisits(next.child)[0]];
    }
    return { steps, owed: before.state.owed, score: mean(first.child), visits: first.child.visits };
  });
}

// How often each space holds each unit some moves ahead, over the sims that pass every filter.
// filters: { [step]: { space, unit } }
function forecast(root, step, filters) {
  const last = Math.max(step, ...Object.keys(filters).map(Number));
  const counts = Array.from(root.state.units, () => [0, 0, 0, 0]);
  let deepest = 0;
  const passes = ({ state }, at) => !filters[at] || state.units[filters[at].space] === filters[at].unit;
  // returns the sims through a node that pass, where a finished game counts at every later step
  const walk = (node, at) => {
    if (owesDiscard(node.state)) return node.children.reduce((sum, child) => sum + (child.visits && walk(child, at)), 0);
    for (let later = at; later <= (node.over ? last : at); later++) if (!passes(node, later)) return 0;
    let sims = node.visits;
    if (at < LINE_MOVES && node.moves) {
      let through = 0;
      for (const child of node.children) if (child?.visits) through += walk(child, at + 1);
      if (at < last) sims = through;
    } else if (at < last && !node.over) {
      return 0;
    }
    if (sims) deepest = Math.max(deepest, node.over ? LINE_MOVES : at);
    if (at === step || node.over && at < step) node.state.units.forEach((unit, space) => counts[space][unit] += sims);
    return sims;
  };
  walk(root, 0);
  return { step, deepest, counts, sims: counts[0].reduce((a, b) => a + b) };
}

let root = null;
let current = 0;
let view = { step: 0, filters: {} };

const report = done => postMessage({
  id: current, done, best: done ? byVisits(root)[0]?.move.id : undefined,
  score: mean(root), lines: lines(root), forecast: forecast(root, view.step, view.filters),
});
// a message task runs after waiting messages, and unlike a timer is not slowed in the background
const { port1, port2 } = new MessageChannel();
const letMessagesIn = () => new Promise(resolve => {
  port1.onmessage = resolve;
  port2.postMessage(null);
});

async function search(id, state, sims) {
  const mine = root = newNode(state);
  let last = performance.now();
  while (mine.visits < sims) {
    await simulate(mine);
    if (id !== current) return;
    if (performance.now() - last < REPORT_MS) continue;
    report(false);
    await letMessagesIn();
    if (id !== current) return;
    last = performance.now();
  }
  report(true);
}

// { id, state, sims } searches a position, { id } alone stops, { view } changes the forecast
onmessage = ({ data }) => {
  if (data.view) {
    view = data.view;
    if (root?.visits) postMessage({ id: current, forecast: forecast(root, view.step, view.filters) });
    return;
  }
  current = data.id;
  if (data.state) search(data.id, data.state, data.sims);
};
