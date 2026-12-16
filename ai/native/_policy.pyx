# cython: language_level=3
"""ai/mcts.py's mask_normalize over its C port in policy.c."""
cimport numpy as cnp
from libc.string cimport memcpy

cnp.import_array()

cdef extern from "policy.h":
    # C bool is one byte, like NumPy's bool
    ctypedef unsigned char bool
    enum: MOVE_VECTOR_LENGTH
    long c_mask_normalize "mask_normalize"(const float *logits, const bool *mask, long *moves, double *priors)


def mask_normalize(logits, mask):
    cdef long moves_buffer[MOVE_VECTOR_LENGTH]
    cdef double priors_buffer[MOVE_VECTOR_LENGTH]
    cdef cnp.npy_intp count = c_mask_normalize(<float *>cnp.PyArray_DATA(logits), <bool *>cnp.PyArray_DATA(mask),
                                               moves_buffer, priors_buffer)
    # Exact sizes: tree nodes keep these arrays
    cdef cnp.ndarray moves = cnp.PyArray_EMPTY(1, &count, cnp.NPY_LONG, 0)
    cdef cnp.ndarray priors = cnp.PyArray_EMPTY(1, &count, cnp.NPY_DOUBLE, 0)
    memcpy(cnp.PyArray_DATA(moves), moves_buffer, count * sizeof(long))
    memcpy(cnp.PyArray_DATA(priors), priors_buffer, count * sizeof(double))
    return moves, priors
