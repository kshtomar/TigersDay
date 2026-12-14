// Runs MCTS off the main thread so the page never freezes while searching
const ORT = 'https://cdn.jsdelivr.net/npm/onnxruntime-web@1.20.1/dist/';
const params = new URLSearchParams(location.search);
importScripts(ORT + 'ort.min.js', ...['constants.js', 'state.js', 'engine.js', 'updater.js', 'replay.js', 'mcts.js'].map(file => `${file}?v=${params.get('v')}`));
// workers have no script tag for ort to find its wasm from
ort.env.wasm.wasmPaths = ORT;
ort.env.wasm.numThreads = 1;

const PROGRESS_MS = 100;
const LINES = 3;
const mcts = new MCTS(new ONNXModelWrapper(params.get('model')));

const report = (done, bestMove) => postMessage({
  done,
  bestMove,
  score: mcts.root.eval,
  visits: mcts.root.visit_count,
  lines: mcts.getTopCandidateLines(LINES),
  moves: mcts.getMoveTree()
});

onmessage = async ({ data }) => {
  let last = performance.now();
  const bestMove = await mcts.findMove(Object.assign(new GameState(), data.state), data.sims, () => {
    if (performance.now() - last < PROGRESS_MS) return;
    last = performance.now();
    report(false);
  });
  report(true, bestMove);
};
