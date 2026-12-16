from array import array
import numpy as np
import random
import cython
from game.constants import *

# compiled by ai/native/build.py against the native game; plain Python uses the reference game
if cython.compiled:
    from cython.cimports.libc.math import log, sqrt
    from cython.cimports.game.native._game import (
        GameState, copy_from, get_legal_moves, get_luck_outcomes, get_next_state, get_state_winner)
    from ai.native._policy import mask_normalize

    # read the C struct directly
    @cython.cfunc
    @cython.inline
    @cython.locals(state=GameState)
    @cython.returns(cython.bint)
    def is_luck(state):
        return state.s.bluck or state.s.mluck

    @cython.cfunc
    @cython.inline
    @cython.locals(state=GameState)
    @cython.returns(cython.long)
    def to_move(state):
        return state.s.to_move
else:
    from math import log, sqrt
    from game.engine import get_legal_moves
    from game.updater import get_luck_outcomes, get_next_state, get_state_winner

    def copy_from(state):
        return state.copy()

    def is_luck(state):
        return state.is_luck

    def to_move(state):
        return state.to_move

    def mask_normalize(logits, mask):
        moves = np.flatnonzero(mask)
        policy = logits[moves]
        policy = np.exp(policy - policy.max())
        policy = policy / policy.sum()
        # filter nonzero moves in numpy for efficiency
        positive = policy > 0
        return moves[positive], policy[positive].astype(np.float64)

# declare constant for typing in C
NEG_INF = -np.inf

def state_key(state):
    return state.vector.tobytes(), state.bluck, state.mluck

class Node:
    def __init__(self, state):
        self.state = state
        # joint indexed lists, visits count playouts through this node only
        self._priors = None
        self._moves = None
        self._visits = None
        self._children = []

        # visit count from every parent
        self.visit_count = 0
        self.eval = 0.0
        # network value or game result
        self.utility = 0.0
        self.luck_offset = 0
        self.is_expanded = False

    # mask and normalize before this
    def expand_decision(self, moves, priors):
        self._moves = moves
        # array for efficiency
        self._priors = array('d', priors.tobytes())
        self._visits = array('l', [0]) * len(moves)
        self.is_expanded = True
        # lazy child creation, start as None
        self._children = [None] * len(self._moves)

class MCTS:
    def __init__(self, model, ipuct = 800, dalpha = 0.5, depsilon = 0.25):
        self.model = model
        self.ipuct = ipuct
        self.dalpha = dalpha
        self.depsilon = depsilon
        self.root = None
        # transposed positions share one node
        self.table = {}
        self.rng = random
        self.np_rng = np.random

    def lookup(self, state):
        key = state_key(state)
        node = self.table.get(key)
        if node is None:
            node = Node(state)
            self.table[key] = node
        return node

    def child(self, node, edge):
        child = node._children[edge]
        if child is None:
            child = self.lookup(get_next_state(node.state, int(node._moves[edge])))
            node._children[edge] = child
        return child

    def expand_luck(self, node):
        node._children = [self.lookup(outcome) for outcome in get_luck_outcomes(node.state)]
        node.is_expanded = True
        # offset for unbiased choice in round robin luck sampling
        node.luck_offset = int(self.rng.random() * len(node._children))

    def search(self, root_state, simulations, depsilon=None):

        # override depsilon for this search
        depsilon = self.depsilon if depsilon is None else depsilon
        assert 0 <= depsilon <= 1, depsilon
        
        # only call search on decision nodes

        if self.root is None:
            self.root = self.lookup(copy_from(root_state))

        # lazy generate dirichlet root noise
        noise = None

        for sim in range(simulations):
            node = self.root
            path = []

            while node.is_expanded or is_luck(node.state):
                # luck is slippery
                if is_luck(node.state):
                    # handle more luck ply
                    if not node.is_expanded:
                        self.expand_luck(node)
                    edge = self.least_visited(node)
                else:
                    # generate noise on simulation 1
                    if node is self.root and noise is None and depsilon > 0:
                        noise = self.np_rng.dirichlet([self.dalpha] * len(self.root._moves))
                    edge = self.select_child(node, noise if node is self.root else None, depsilon=depsilon)
                path.append((node, edge))
                node = self.child(node, edge)

            reward = get_state_winner(node.state)
            if reward != 0:
                # skip expansion if this is a win
                node.visit_count += 1
                node.eval = reward
            else:
                value, raw_logits = self.model.predict(node.state)
                legal_mask = get_legal_moves(node.state)
                moves, priors = mask_normalize(raw_logits, legal_mask)
                node.expand_decision(moves, priors)
                node.visit_count = 1
                node.utility = value
                node.eval = value
            self.backtrack(path)

        return self.root

    def least_visited(self, node):
        # default to luck offset
        best = node.luck_offset
        for t in range(1, len(node._children)):
            i = (node.luck_offset + t) % len(node._children)
            if node._children[i].visit_count < node._children[best].visit_count:
                best = i
        return best

    def backtrack(self, path):
        # recompute so transposed values flow along path
        for node, edge in reversed(path):
            node.visit_count += 1
            total, count = 0.0, 0
            if is_luck(node.state):
                # outcomes are equally likely
                for child in node._children:
                    if child.visit_count:
                        total += child.eval
                        count += 1
                node.eval = total / count
            else:
                node._visits[edge] += 1
                total = node.utility
                for j in range(len(node._children)):
                    if node._visits[j]:
                        total += node._visits[j] * node._children[j].eval
                node.eval = total / node.visit_count

    def select_child(self, node, noise=None, depsilon=None):
        weight = self.depsilon if depsilon is None else depsilon
        best_score, best = NEG_INF, -1
        # calculate once for every child
        puct = 1.25 + log((node.visit_count + self.ipuct) / self.ipuct)
        visits_sqrt = sqrt(node.visit_count)
        mysore = to_move(node.state) == 1
        parent_eval = node.eval
        for i in range(len(node._children)):
            child = node._children[i]
            visits = node._visits[i]
            # assume unplayed nodes are as good as parent
            value = child.eval if child is not None and child.visit_count else parent_eval
            # flip evaluation for mysore
            exploitation = -value if mysore else value
            prior = node._priors[i]
            if noise is not None:
                prior = (1-weight) * prior + weight * float(noise[i])
            # blend dirichlet noise at select time
            exploration = puct * prior * (visits_sqrt / (1 + visits))
            score = exploitation + exploration
            if score > best_score:
                best_score, best = score, i
        return best

    # retain subtree if mcts already has it
    def update_root(self, state):
        self.root = self.table.get(state_key(state))
        # walk tree to build clean table
        self.table = {}
        stack = [self.root] if self.root is not None else []
        while stack:
            node = stack.pop()
            key = state_key(node.state)
            if key not in self.table:
                self.table[key] = node
                for child in node._children:
                    if child is not None:
                        stack.append(child)

    def find_move(self, state, simulations, temperature=0.0, *, depsilon=None):
        root = self.search(state, simulations, depsilon=depsilon)
        counts = np.zeros(MOVE_VECTOR_LENGTH, dtype=np.float32)
        for i in range(len(root._moves)):
            counts[root._moves[i]] = root._visits[i]

        # fallback if no visits
        if counts.sum() == 0:
            move = int(np.argmax(counts))
            policy = np.zeros(MOVE_VECTOR_LENGTH, dtype=np.float32)
            policy[move] = 1.0
            return move, policy

        # always train on full policy distribution
        policy = counts / counts.sum()

        if temperature == 0.0:
            return int(np.argmax(counts)), policy

        # temperature affects move choice
        counts **= 1.0 / temperature
        tpolicy = counts / counts.sum()
        move = int(self.np_rng.choice(MOVE_VECTOR_LENGTH, p=tpolicy))
        return move, policy
