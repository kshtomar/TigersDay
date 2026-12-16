cimport cython
from game.native._game cimport GameState

cdef double NEG_INF

cdef class Node:
    cdef public GameState state
    cdef public long[::1] _moves, _visits
    cdef public double[::1] _priors
    cdef public list _children
    cdef public long visit_count, luck_offset
    cdef public bint is_expanded
    cdef public double eval, utility

    cpdef expand_decision(self, moves, priors)

cdef class MCTS:
    cdef public object model, rng, np_rng
    cdef public double ipuct, dalpha, depsilon
    cdef public Node root
    cdef public dict table

    @cython.locals(node=Node)
    cpdef Node lookup(self, state)

    @cython.locals(child=Node)
    cdef Node child(self, Node node, long edge)

    cpdef expand_luck(self, Node node)

    @cython.locals(node=Node, sim=long, edge=long, reward=long, value=double, noise=double[::1], path=list)
    cpdef Node search(self, root_state, simulations, depsilon=*)

    @cython.locals(best=long, t=long, i=long)
    cpdef long least_visited(self, Node node)

    @cython.locals(node=Node, child=Node, edge=long, j=long, total=double, count=long)
    cpdef backtrack(self, list path)

    @cython.locals(child=Node, weight=double, i=long, best=long, puct=double, visits_sqrt=double,
                   parent_eval=double, value=double, prior=double,
                   exploitation=double, exploration=double, score=double,
                   best_score=double, mysore=bint, visits=long)
    cpdef long select_child(self, Node node, double[::1] noise=*, depsilon=*)
