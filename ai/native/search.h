// ai/mcts.py in C++, with its names and order. It stops at every position the network has to judge.
#include <cassert>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <utility>
#include <vector>

#include "game.h"

const double IPUCT = 800;

struct Node {
    State state;
    // visit count from every parent
    int visit_count = 0;
    double eval = 0;
    // network value or game result
    double utility = 0;
    int luck_offset = 0;
    bool is_expanded = false;
    // its edges are first to first + count - 1
    int first = 0, count = 0;
};

struct Edge {
    double prior = 0;
    int move = 0;
    // counts playouts through this edge only
    int visits = 0;
    // lazy child creation, -1 until played
    int child = -1;
};

struct Tree {
    // the root comes first
    std::vector<Node> nodes;
    std::vector<Edge> edges;
    // transposed positions share one node: its number by hash of its state, -1 is free, at least half are free
    std::vector<int> table;

    int simulations = 0;
    double depsilon = 0;
    // dirichlet root noise, empty until this search needs it
    std::vector<double> noise;
    // nodes on the way down with the edge taken, then the position it stopped at
    std::vector<std::pair<int, int>> path;
    int leaf = -1;

    // Python's random numbers
    void *rng = nullptr, *np_rng = nullptr;
    double (*random)(void *rng) = nullptr;
    void (*dirichlet)(void *np_rng, std::vector<double> &noise) = nullptr;
};

static uint64_t hash_state(const State &state) {
    uint64_t hash = state.bluck * 8 + state.mluck;
    for (int i = 0; i < GAME_VECTOR_LENGTH; i += 8) {
        uint64_t word = 0;
        memcpy(&word, state.vector + i, i + 8 < GAME_VECTOR_LENGTH ? 8 : GAME_VECTOR_LENGTH - i);
        hash = (hash ^ word) * 0x9E3779B97F4A7C15;
        hash ^= hash >> 32;
    }
    return hash;
}

static bool same_state(const State &a, const State &b) {
    return !memcmp(a.vector, b.vector, GAME_VECTOR_LENGTH) && a.bluck == b.bluck && a.mluck == b.mluck;
}

// where this state is in the table, or the free place it would take
static size_t find(const Tree &tree, const State &state) {
    size_t mask = tree.table.size() - 1, i = hash_state(state) & mask;
    while (tree.table[i] >= 0 && !same_state(tree.nodes[tree.table[i]].state, state)) i = (i + 1) & mask;
    return i;
}

static void rebuild_table(Tree &tree, size_t size) {
    tree.table.assign(size, -1);
    for (size_t n = 0; n < tree.nodes.size(); n++) tree.table[find(tree, tree.nodes[n].state)] = n;
}

static int lookup(Tree &tree, const State &state) {
    // powers of two, so a mask wraps around
    if (tree.table.size() <= 2 * tree.nodes.size()) rebuild_table(tree, tree.table.empty() ? 256 : 2 * tree.table.size());
    int &number = tree.table[find(tree, state)];
    if (number < 0) {
        number = tree.nodes.size();
        tree.nodes.emplace_back();
        tree.nodes.back().state = state;
    }
    return number;
}

static int child(Tree &tree, int n, int edge) {
    int e = tree.nodes[n].first + edge;
    if (tree.edges[e].child < 0) {
        State next;
        get_next_state(&tree.nodes[n].state, tree.edges[e].move, &next);
        tree.edges[e].child = lookup(tree, next);
    }
    return tree.edges[e].child;
}

static void expand_luck(Tree &tree, int n) {
    int first = tree.edges.size(), count = count_luck_outcomes(&tree.nodes[n].state);
    for (int i = 0; i < count; i++) {
        State outcome;
        get_luck_outcome(&tree.nodes[n].state, i, &outcome);
        Edge edge;
        edge.child = lookup(tree, outcome);
        tree.edges.push_back(edge);
    }
    Node &node = tree.nodes[n];
    node.first = first;
    node.count = count;
    node.is_expanded = true;
    // offset for unbiased choice in round robin luck sampling
    node.luck_offset = tree.random(tree.rng) * count;
}

// mask_normalize over the legal moves, in float32 like the NumPy
static void expand_decision(Tree &tree, Node &node, const float *logits) {
    long moves[MOVE_VECTOR_LENGTH];
    float policy[MOVE_VECTOR_LENGTH];
    long count = list_legal_moves(&node.state, moves);
    float max = -INFINITY, sum = 0;
    for (int i = 0; i < count; i++) max = fmaxf(max, logits[moves[i]]);
    for (int i = 0; i < count; i++) sum += policy[i] = expf(logits[moves[i]] - max);
    node.first = tree.edges.size();
    for (int i = 0; i < count; i++) {
        float prior = policy[i] / sum;
        if (prior > 0) {
            Edge edge;
            edge.move = moves[i];
            edge.prior = prior;
            tree.edges.push_back(edge);
        }
    }
    node.count = tree.edges.size() - node.first;
    // a broken network leaves no priors
    assert(node.count);
    node.is_expanded = true;
}

static int least_visited(const Tree &tree, const Node &node) {
    const Edge *edges = &tree.edges[node.first];
    // default to luck offset
    int best = node.luck_offset;
    for (int t = 1; t < node.count; t++) {
        int i = (node.luck_offset + t) % node.count;
        if (tree.nodes[edges[i].child].visit_count < tree.nodes[edges[best].child].visit_count) best = i;
    }
    return best;
}

static int select_child(const Tree &tree, const Node &node, const double *noise) {
    const Edge *edges = &tree.edges[node.first];
    double best_score = -INFINITY;
    int best = -1;
    // calculate once for every child
    double puct = 1.25 + log((node.visit_count + IPUCT) / IPUCT);
    double visits_sqrt = sqrt(node.visit_count);
    bool mysore = node.state.to_move == MYSORE_CARD;
    for (int i = 0; i < node.count; i++) {
        const Edge &edge = edges[i];
        // assume unplayed nodes are as good as parent
        double value = edge.visits ? tree.nodes[edge.child].eval : node.eval;
        double prior = edge.prior;
        // blend dirichlet noise at select time
        if (noise) prior = (1 - tree.depsilon) * prior + tree.depsilon * noise[i];
        // flip evaluation for mysore
        double score = (mysore ? -value : value) + puct * prior * (visits_sqrt / (1 + edge.visits));
        if (score > best_score) {
            best_score = score;
            best = i;
        }
    }
    assert(best >= 0);
    return best;
}

static void backtrack(Tree &tree) {
    // recompute so transposed values flow along path
    for (; !tree.path.empty(); tree.path.pop_back()) {
        Node &node = tree.nodes[tree.path.back().first];
        Edge *edges = &tree.edges[node.first];
        node.visit_count++;
        if (is_luck(&node.state)) {
            // outcomes are equally likely
            double total = 0;
            int count = 0;
            for (int i = 0; i < node.count; i++) {
                const Node &child = tree.nodes[edges[i].child];
                if (child.visit_count) {
                    total += child.eval;
                    count++;
                }
            }
            node.eval = total / count;
        } else {
            edges[tree.path.back().second].visits++;
            double total = node.utility;
            for (int i = 0; i < node.count; i++)
                if (edges[i].visits) total += edges[i].visits * tree.nodes[edges[i].child].eval;
            node.eval = total / node.visit_count;
        }
    }
}

static void start_search(Tree &tree, const State &state, int simulations, double depsilon) {
    if (tree.nodes.empty()) lookup(tree, state);
    tree.simulations = simulations;
    tree.depsilon = depsilon;
    tree.noise.clear();
}

// plays simulations up to the next position for the network, or returns false once they are done
static bool advance(Tree &tree) {
    while (tree.simulations) {
        tree.simulations--;
        int n = 0;
        while (tree.nodes[n].is_expanded || is_luck(&tree.nodes[n].state)) {
            int edge;
            // luck is slippery
            if (is_luck(&tree.nodes[n].state)) {
                if (!tree.nodes[n].is_expanded) expand_luck(tree, n);
                edge = least_visited(tree, tree.nodes[n]);
            } else {
                bool noisy = n == 0 && tree.depsilon > 0;
                if (noisy && tree.noise.empty()) {
                    tree.noise.resize(tree.nodes[0].count);
                    tree.dirichlet(tree.np_rng, tree.noise);
                }
                edge = select_child(tree, tree.nodes[n], noisy ? tree.noise.data() : nullptr);
            }
            tree.path.push_back({n, edge});
            n = child(tree, n, edge);
        }
        tree.leaf = n;
        Node &node = tree.nodes[n];
        int reward = get_state_winner(&node.state);
        if (!reward) return true;
        // skip expansion if this is a win
        node.visit_count++;
        node.eval = reward;
        backtrack(tree);
    }
    return false;
}

// finishes the simulation advance stopped in
static void judge(Tree &tree, double value, const float *logits) {
    Node &node = tree.nodes[tree.leaf];
    expand_decision(tree, node, logits);
    node.visit_count = 1;
    node.utility = node.eval = value;
    backtrack(tree);
}

// keeps what this state can reach, as the new root
static void update_root(Tree &tree, const State &state) {
    std::vector<Node> nodes;
    std::vector<Edge> edges;
    int root = tree.nodes.empty() ? -1 : tree.table[find(tree, state)];
    if (root >= 0) {
        // where each node moves to
        std::vector<int> moved(tree.nodes.size(), -1), order = {root};
        moved[root] = 0;
        for (size_t n = 0; n < order.size(); n++) {
            nodes.push_back(tree.nodes[order[n]]);
            Node &node = nodes.back();
            const Edge *from = &tree.edges[node.first];
            node.first = edges.size();
            for (int i = 0; i < node.count; i++) {
                edges.push_back(from[i]);
                int &child = edges.back().child;
                if (child < 0) continue;
                if (moved[child] < 0) {
                    moved[child] = order.size();
                    order.push_back(child);
                }
                child = moved[child];
            }
        }
    }
    tree.nodes.swap(nodes);
    tree.edges.swap(edges);
    rebuild_table(tree, tree.table.size());
}
