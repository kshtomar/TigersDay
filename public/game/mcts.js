// Monte Carlo tree search guided by the network, ported from ai/mcts.py; runs in search-worker.js
(function (global) {
  'use strict';

  const { MYSORE_CARD } = global.Constants;
  const { getLegalMoves } = global.Engine;
  const { getNextState, getLuckOutcomes, getStateWinner } = global.Updater;
  const { notateMove } = global.Replay;

  // moves shown in an engine line, and forecast steps
  const LINE_MOVES = 6;
  // exploration grows slowly with visits, as in ai/mcts.py
  const PUCT = 1.25;
  const IPUCT = 800;
  const PROGRESS_SIMS = 50;

  class MCTSNode {
    constructor(state, parent = null, move = null, prior = 0.0) {
      this.state = state;
      this.parent = parent;
      this.move = move;
      this.prior = prior;
      this._moves = [];
      this._priors = [];
      this._nodes = [];
      this._children = null;
      this.visit_count = 0;
      this.value_sum = 0.0;
      this.offset = 0;
    }

    // an unvisited node takes its parent's eval
    get eval() {
      if (this.parent && this.visit_count === 0) {
        return this.parent.eval;
      }
      return this.visit_count > 0 ? this.value_sum / this.visit_count : 0.0;
    }

    get is_expanded() {
      return this._nodes.length > 0;
    }

    // Expose the tree in action order; search creates only selected nodes.
    get children() {
      if (this._children === null) {
        this._children = new Map();
        for (let i = 0; i < this._nodes.length; i++) {
          this._nodes[i] ??= new MCTSNode(null, this, this._moves[i], this._priors[i]);
          this._children.set(this._moves[i], this._nodes[i]);
        }
      }
      return this._children;
    }

    // round robin from a random offset for unbiased luck sampling
    get luck_child() {
      return this._nodes[(this.offset + this.visit_count) % this._nodes.length];
    }

    // lazy child creation, start as null
    expand_decision(moves, priors) {
      this._moves = moves;
      this._priors = priors;
      this._nodes = new Array(moves.length).fill(null);
      this._children = null;
    }

    expand_luck() {
      const outcomes = getLuckOutcomes(this.state);
      const prior = 1.0 / outcomes.length;
      this._moves = outcomes.map((_, i) => i);
      this._priors = outcomes.map(() => prior);
      this._nodes = outcomes.map((outcome, i) => new MCTSNode(outcome, this, i, prior));
      this._children = null;
      this.offset = Math.floor(Math.random() * outcomes.length);
    }
  }

  // The network in ONNX Runtime Web: a position's value, and logits over every move
  class ONNXModelWrapper {
    constructor(modelPath) {
      this.session = ort.InferenceSession.create(modelPath, { executionProviders: ['wasm'] });
    }

    async predict(state) {
      const session = await this.session;
      const input = new ort.Tensor('float32', Float32Array.from(state.vector), [1, state.vector.length]);
      const results = await session.run({ [session.inputNames[0]]: input });
      const [value, logits] = session.outputNames.map(name => results[name].data);
      return { value: value[0], rawLogits: logits };
    }
  }

  class MCTS {
    constructor(model) {
      this.model = model;
      this.root = null;
    }

    selectChild(node) {
      // calculate once for every child
      const puct = PUCT + Math.log((node.visit_count + IPUCT) / IPUCT);
      const visitsSqrt = Math.sqrt(node.visit_count);
      const mysore = node.state.to_move === MYSORE_CARD;
      const parentEval = node.value_sum / node.visit_count;
      let bestScore = -Infinity;
      let bestIndex = -1;

      for (let i = 0; i < node._nodes.length; i++) {
        const child = node._nodes[i];
        const visits = child ? child.visit_count : 0;
        const value = visits ? child.value_sum / visits : parentEval;
        // flip evaluation for mysore
        const exploitation = mysore ? -value : value;
        const exploration = puct * node._priors[i] * (visitsSqrt / (1 + visits));
        const score = exploitation + exploration;

        if (score > bestScore) {
          bestScore = score;
          bestIndex = i;
        }
      }

      node._nodes[bestIndex] ??= new MCTSNode(null, node, node._moves[bestIndex], node._priors[bestIndex]);
      return node._nodes[bestIndex];
    }

    backpropagate(node, value) {
      for (let curr = node; curr !== null; curr = curr.parent) {
        curr.visit_count += 1;
        curr.value_sum += value;
      }
    }

    // Legal moves and their softmax priors, leaving out priors that underflow to zero
    async expand(node) {
      const { value, rawLogits } = await this.model.predict(node.state);
      const legal = getLegalMoves(node.state);
      const moves = [...legal.keys()].filter(move => legal[move]);
      const maxLogit = Math.max(...moves.map(move => rawLogits[move]));
      const exps = moves.map(move => Math.exp(rawLogits[move] - maxLogit));
      const sum = exps.reduce((a, b) => a + b);
      const policy = exps.map(e => e / sum);
      node.expand_decision(moves.filter((_, i) => policy[i] > 0), policy.filter(p => p > 0));
      return value;
    }

    // fresh tree every search so the bot never thinks beyond its sims
    async search(rootState, simulations, onProgress) {
      const root = this.root = new MCTSNode(rootState.copy());

      for (let sim = 0; sim < simulations; sim++) {
        let node = root;
        while (node.is_expanded) {
          node = node.state.is_luck ? node.luck_child : this.selectChild(node);
        }
        node.state ??= getNextState(node.parent.state, node.move);
        while (node.state.is_luck) {
          if (!node.is_expanded) node.expand_luck();
          node = node.luck_child;
        }
        const winner = getStateWinner(node.state);
        this.backpropagate(node, winner || await this.expand(node));
        if (sim % PROGRESS_SIMS === 0) onProgress();
      }
      return root;
    }

    // the most visited move, none in a finished game, which the eval bar still searches
    async findMove(state, simulations, onProgress) {
      const root = await this.search(state, simulations, onProgress);
      return mostVisited(root)?.[0];
    }

    // Each of the most visited root moves, followed by the most visited reply until random discards
    getTopCandidateLines(limit) {
      const rootState = this.root.state;
      return [...this.root.children]
        .sort((a, b) => b[1].visit_count - a[1].visit_count)
        .slice(0, limit)
        .map(([move, node]) => {
          const moves = [move];
          const names = [notateMove(rootState, move)];
          let state = getNextState(rootState, move);
          for (let curr = node; !state.is_luck && curr.children.size > 0 && moves.length < LINE_MOVES;) {
            const [next, child] = mostVisited(curr);
            moves.push(next);
            names.push(notateMove(state, next));
            state = getNextState(state, next);
            curr = child;
          }
          // one random discard per lost battle or Cavalry Raid
          const discards = [...Array(state.bluck).fill('british'), ...Array(state.mluck).fill('mysore')];
          return { moves, names, discards, eval: Number(node.eval.toFixed(2)), visits: node.visit_count };
        });
    }

    // The board at the root, then after each move the search reached, random discards resolved,
    // as the nearest earlier entry, moves ahead, sims through it, and each node's
    // piece: 0 fresh army, 1 tired army, 2 fort, 3 empty
    getMoveTree() {
      const tree = [];
      const board = state => {
        const fresh = state.fresh_armies, tired = state.tired_armies, forts = state.forts;
        return Array.from(fresh, (_, i) => fresh[i] ? 0 : tired[i] ? 1 : forts[i] ? 2 : 3);
      };
      const walk = (node, parent, step) => {
        const ended = getStateWinner(node.state) !== 0;
        if (ended || !node.state.is_luck) {
          if (step > LINE_MOVES) return;
          tree.push({ parent, step, visits: node.visit_count, ended, board: board(node.state) });
          parent = tree.length - 1;
          step++;
        }
        for (const child of node._nodes) if (child?.visit_count) walk(child, parent, step);
      };
      walk(this.root, -1, 0);
      return tree;
    }
  }

  // The child with the most visits, as [move, node]; the first such in move order
  function mostVisited(node) {
    let best = null;
    for (const entry of node.children) if (!best || entry[1].visit_count > best[1].visit_count) best = entry;
    return best;
  }

  Object.assign(global, { ONNXModelWrapper, MCTS });
})(self);
