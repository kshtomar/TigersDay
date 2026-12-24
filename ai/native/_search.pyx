"""ai/mcts.py's search over its C++ port in search.h, for one tree."""
import numpy as np
from libcpp.vector cimport vector
from game.native._game cimport GameState, State

cdef extern from "search.h":
    cdef cppclass Node:
        State state
        int first, count
        double eval

    cdef cppclass Edge:
        int move, visits

    cdef cppclass Tree:
        vector[Node] nodes
        vector[Edge] edges
        int leaf
        void *rng
        void *np_rng
        double (*random)(void *rng) noexcept
        void (*dirichlet)(void *np_rng, vector[double] &noise) noexcept

    void start_search(Tree &tree, const State &state, int simulations, double depsilon)
    bint advance(Tree &tree)
    void judge(Tree &tree, double value, const float *logits)
    void update_root(Tree &tree, const State &state)


cdef double random(void *rng) noexcept:
    return (<object>rng).random()


cdef void dirichlet(void *np_rng, vector[double] &noise) noexcept:
    for i, draw in enumerate((<object>np_rng).dirichlet([0.5] * noise.size())):
        noise[i] = draw


cdef class Search:
    cdef Tree tree
    # held for as long as the tree draws from them
    cdef object rng, np_rng

    def __init__(self, rng, np_rng):
        self.rng, self.np_rng = rng, np_rng
        self.tree.rng, self.tree.np_rng = <void *>rng, <void *>np_rng
        self.tree.random, self.tree.dirichlet = random, dirichlet

    def update_root(self, GameState state):
        update_root(self.tree, state.s)

    def start(self, GameState state, int simulations, double depsilon):
        start_search(self.tree, state.s, simulations, depsilon)

    # searches up to the next position for the network, or returns False once the simulations are done
    def advance(self):
        return advance(self.tree)

    # that position
    @property
    def leaf(self):
        cdef GameState leaf = GameState.__new__(GameState)
        leaf.s = self.tree.nodes[self.tree.leaf].state
        return leaf

    # the network's answer to it
    def judge(self, double value, const float[::1] logits):
        judge(self.tree, value, &logits[0])

    # the root's legal moves and how often each was played
    @property
    def moves(self):
        cdef Node *root = &self.tree.nodes[0]
        return np.array([self.tree.edges[root.first + i].move for i in range(root.count)])

    @property
    def visits(self):
        cdef Node *root = &self.tree.nodes[0]
        return np.array([self.tree.edges[root.first + i].visits for i in range(root.count)])

    @property
    def value(self):
        return self.tree.nodes[0].eval
