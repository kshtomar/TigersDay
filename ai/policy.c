// ai/mcts.py:mask_normalize in C: softmax over the legal moves' logits, in float32 like the NumPy.
#include <math.h>
#include "policy.h"

long mask_normalize(const float *logits, const bool *mask, long *moves, double *priors) {
    // moves = np.flatnonzero(mask); policy = logits[moves]
    float policy[MOVE_VECTOR_LENGTH];
    long count = 0;
    for (int i = 0; i < MOVE_VECTOR_LENGTH; i++) {
        if (mask[i]) {
            moves[count] = i;
            policy[count] = logits[i];
            count++;
        }
    }

    // policy = np.exp(policy - policy.max())
    float max = -INFINITY;
    for (long k = 0; k < count; k++) max = fmaxf(max, policy[k]);
    float sum = 0;
    for (long k = 0; k < count; k++) {
        policy[k] = expf(policy[k] - max);
        sum += policy[k];
    }

    // policy = policy / policy.sum(), then keep moves whose prior did not underflow
    long positive = 0;
    for (long k = 0; k < count; k++) {
        float prior = policy[k] / sum;
        if (prior > 0) {
            moves[positive] = moves[k];
            priors[positive] = prior;
            positive++;
        }
    }
    return positive;
}
