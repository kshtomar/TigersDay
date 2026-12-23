## Page 1

1

Superhuman AI for Generals.io
Using Self-Play Reinforcement Learning
Matej Straka1 , Viliam Lisý2 , and Martin Schmid1,3

arXiv:2606.23348v2 [cs.LG] 18 Oct 2026

2

1
Department of Applied Mathematics, Charles University, Prague, Czech Republic
Department of Computer Science, Faculty of Electrical Engineering, Czech Technical University in Prague, Czech Republic
3
EquiLibre Technologies, Inc.
Correspondence: straka@kam.mff.cuni.cz

Abstract—We present a superhuman AI agent for
G ENERALS . IO, a real-time strategy game that combines longhorizon planning, imperfect information, and combinatorially
large state and action spaces. Much prior work on large
games relies on heavy machinery such as leagues of past
opponents, reward shaping, and human data. We instead train
a transformer policy with plain policy-gradient self-play on the
sparse win/loss reward, and carefully ablate which ingredients
carry the performance: an exponential moving average of the
parameters is consistently the stronger deployment policy, and
training only on the highest-advantage samples halves the cost
of a training iteration. With seven days on four GPUs the agent
reaches superhuman play: it ranked first in all ten weekly
standings of a two-month deployment on the public 1v1 ladder,
and it beat the two strongest humans 189–67 and 32–18. We
also release a JAX-native simulator that reaches over 40 million
frames per second on one GPU.
Index Terms—Real-time strategy games, reinforcement learning, self-play, imperfect information, superhuman AI.

I. I NTRODUCTION
AMES have driven much of modern deep reinforcement
learning, from Chess and Go [1] to Poker [2], [3],
Stratego [4], StarCraft II [5], and Dota 2 [6].
The training pipeline behind many of these results decomposes into two nested loops. An inner loop trains a single policy with reinforcement learning—typically a policy gradient—
against a pool of opponents. An outer loop constructs that
pool: it decides which policies enter it, how they are weighted,
and when to introduce new ones. Fictitious play and its neural
counterpart NFSP [7] aggregate past best-responses into an
average policy that becomes the inner-loop opponent; the
double-oracle family [8] and PSRO [9] grow a population
by best-responding to a meta-Nash over the existing set; the
AlphaStar league [5] maintains a structured pool of main
agents, main exploiters, and league exploiters. The outer loop
is what differs across approaches; the inner loop is, modulo
neural architecture and regularization, a policy improvement
step. In plain self-play the pool contains only one policy, the
current one, and the outer loop is trivial.
A natural question is whether the outer loop is doing
essential work at scale, or whether a sufficiently well-tuned

G

This work has been submitted to the IEEE for possible publication.
Copyright may be transferred without notice, after which this version may
no longer be accessible.

inner loop suffices on its own. On standard imperfectinformation benchmarks, Rudolph et al. [10] report that a
generic policy gradient with a simple regularizer matches
or exceeds full PSRO, NFSP, and CFR pipelines once carefully tuned. Sokota et al. [11] extend this to a large game,
reaching superhuman play in Stratego with a single regularized policy-gradient learner [12]. At real-time strategy (RTS)
scale, OpenAI Five [6] reached superhuman performance in
Dota 2 using PPO without human demonstrations, but combined current-policy self-play with an adaptively sampled pool
of historical opponents and dense hand-designed rewards.
Here we investigate whether current-policy-only self-play can
achieve top-level performance in G ENERALS . IO using sparse
terminal rewards.
We answer this in the affirmative for G ENERALS . IO, an
RTS with an active community of several thousand players
and competitive bots. Unlike StarCraft II or Dota 2, it is light
and simple enough to train on a single GPU while retaining a
rich set of strategic and tactical challenges: resource allocation,
opponent modeling, and deception under fog of war. One rule
set covers three modes (1v1, 2v2, and free-for-all) spanning
two-player zero-sum, team, and n-player general-sum play. To
make this kind of comparison cheap and reproducible in the
first place, we also release a JAX-native simulator that reaches
tens of millions of frames per second on a single GPU and
exposes all three modes through a shared interface.
Contributions
A superhuman agent from policy-gradient methods1
(Sections V and VI). We train a transformer policy endto-end with sparse win/loss reward, sample filtering, and
an exponential moving average (EMA) of its parameters.
The agent ranks first in ten consecutive official weekly
standings of the public 1v1 ladder over a two-month
deployment, first when Elo and OpenSkill ratings are
recomputed over all 173,776 ranked games of that period,
and wins 82.5% of its 1,147 rated games, 70% against
the players rated 100 and above.
• Ablations (Section VII) that isolate which ingredients
of the recipe carry the weight. We find that a parameter EMA, rather than the last iterate, is consistently
•

1 The training code is released as open source; available at https://github.
com/strakam/AverageJoe.


## Page 2

2

(a) 1v1

(b) 2v2

(c) Free-for-all

Fig. 1: The three game formats supported by the environment.

the stronger deployment policy, and that top-advantage
filtering, training on only the highest-absolute-advantage
fraction of collected samples, halves the wall-clock cost
of a training iteration.
• A JAX-native
G ENERALS . IO environment2 that
reaches tens of millions of frames per second on a single
GPU and supports all three game modes through a shared
action and observation interface, a testbed for research in
cooperative and general-sum multi-agent reinforcement
learning (all learning results in this paper are for 1v1).

strongest non-learning agent, which wins close to 100% of
games against either. Human.exe combines a wide range of
graph algorithms and dynamic programming, and was until recently the top bot on the leaderboard. Straka and Schmid [17]
introduced a gym-like, NumPy-based G ENERALS . IO environment and trained a PPO agent that reached a top-25 placement on the 1v1 leaderboard, above Human.exe, relying on
behavior cloning from expert replays, potential-based reward
shaping, and population-based self-play.

II. R ELATED W ORK

III. P RELIMINARIES

A. Policy-Gradient Methods in Zero-Sum Games
Rudolph et al. [10] hypothesize that, with proper tuning,
generic policy-gradient methods are competitive with or superior to specialized game-theoretic alternatives (CFR [13],
fictitious play [14], double-oracle [8], PSRO [9]) in imperfectinformation games, and support this with a large exploitability
study on standard benchmarks. Sokota et al. [11] and Perolat
et al. [4] apply the same idea at scale, using two regularized
policy gradients, magnetic mirror descent (MMD) [12] and RNaD respectively, to reach top-level play in Stratego. We add
a case study showing that policy-gradient self-play also scales
to a large real-time strategy game.
B. Prior G ENERALS . IO Work
Bhatia et al. [15] highlighted G ENERALS . IO as a promising
testbed for AI research and built a data-collection and botintegration framework, and used it to analyse the rule-based
agent Flobot. Xu et al. [16] likewise framed G ENERALS . IO
as a cost-effective analogue of Dota 2 and StarCraft II, and
proposed a hierarchical self-play agent (HASP) that reaches
a reported 77% win rate against Flobot. Neither released
an RL-friendly environment supporting the vectorized parallel
rollouts that large-scale training depends on. Both agents are
also far below the community-developed Human.exe, the
2 The environment is released as open source; available at https://github.

com/strakam/generals-bots.

We focus on 1v1 G ENERALS . IO, modeled as a two-player
partially observable stochastic game (POSG) [18]; the formalism extends naturally to the 2v2 and free-for-all modes
our environment also supports (Section IV-E). At each turn
t, the global state is st ; each player i ∈ {0, 1} observes
(i)
(i)
ot rather than the full state and selects an action at ∼
(i)
πθ (· | ht ) from a shared
policy used in self-play, where
(i)
(i)
(i) 
ht = ϕ o1 , . . . , ot augments the current observation with
memory of earlier ones (Sec. S-I of the supplementary mate(0) (1)
rial3 ). The joint action at = (at , at ) drives a deterministic
transition st+1 = f (st , at ); randomness enters only through
the initial-state distribution, which samples the map layout
and the two generals’ positions. Imperfect information arises
both from the fog of war and from the simultaneity of moves:
each player chooses without observing the other’s action. The
reward is sparse, terminal, and zero-sum: at the end of the
game the winner receives r = +1 and the loser r = −1.
The agent is trained by self-play to maximize the expected
terminal outcome Eτ ∼πθ [r] with Proximal Policy Optimization
(PPO) [19], an on-policy policy-gradient algorithm; we refer
the reader unfamiliar with reinforcement learning to Sutton
and Barto [20] for a thorough introduction. At each iteration
we collect a batch of self-play trajectories under the current
3 This article has supplementary downloadable material available at http://
ieeexplore.ieee.org, provided by the authors. It contains the observation layout,
hyperparameters, simulator benchmarks and validation, and ablation details.


## Page 3

3

policy πθk , estimate the advantage Ât of each action, and
update θ by ascending the clipped surrogate
h
i
J(θ) = Et min ρt (θ) Ât , clip(ρt (θ), 1 − ϵ, 1 + ϵ) Ât ,
(1)
where ρt (θ) = πθ (at | ht )/πθk (at | ht ) is the probability ratio
between the updated policy and the policy πθk that collected
the data. Clipping ρt (θ) to [1 − ϵ, 1 + ϵ] caps how far a
single update can move the policy from πθk , which keeps
on-policy updates stable. Because self-play makes the learner
its own opponent, the distribution it trains against shifts as θ
changes, so we add an entropy bonus to keep the policy from
collapsing prematurely onto narrow strategies. We give the
full objective, including this regularizer and the value-function
loss, in Section V-B.
IV. G AME D ESCRIPTION
G ENERALS . IO is a multiplayer real-time strategy game on
a grid with partial observability. Each player commands an
army that grows over time, expands across the grid, and tries
to capture the opponent’s general while defending their own.
Resource allocation, opponent modeling, and deception under
fog of war together support a wide range of strategies and
emergent behaviors. The same rule set covers 1v1, 2v2, and
free-for-all formats (Fig. 1), exposed through our JAX-native
environment via a shared gym-like interface.
The rest of this section walks through the rules in detail: how maps are generated, what each player sees, how
armies grow, and how movement and combat resolve. We
then describe the team and free-for-all variants, sketch the
strategic depth the rules give rise to, and close with the JAX
environment we release alongside the agent.
A. Grid Generation
In the official G ENERALS . IO game, matches are played on
an H × W grid (up to 23 × 23) populated with four cell types:
plain (traversable), mountain (impassable), general (a player’s
base), and castle (army-generating cell). The map generator
fills a random 20% of cells with mountains and places 9–11
neutral castles, each pre-loaded with 40–50 neutral units. The
two generals are placed at least 17 steps apart, and each player
is guaranteed at least one neutral castle within radius 6 of their
general.
B. Ownership and Partial Observability
Each cell is either neutral or owned by a single player.
A fog-of-war mechanic restricts each player’s view to the
cells they own together with the Moore (8-cell) neighborhood
around them; all other cells are hidden (Fig. 2). In parallel, a
public global scoreboard (Fig. 3) exposes each player’s total
owned-cell count and aggregate army count. By watching how
these totals evolve, both players can infer what the opponent
is doing despite the fog of war, for instance whether they are
expanding or consolidating, and bound the maximum army the
opponent could have stockpiled at their base.

C. Army Growth
Players grow their armies through two production mechanisms acting on different timescales. Generals and owned
castles produce one unit every other turn. In addition, every
50 turns the entire territory ticks: each plain cell the player
owns gains one unit simultaneously. Capturing a neutral castle
requires paying down its 40–50 starting units through combat;
once captured, it produces like any owned castle.
D. Movement and Combat
Gameplay advances in turns; in the browser version each
turn lasts 0.5 seconds, and all players’ moves are resolved
simultaneously. On each turn, a player selects one of their
owned cells and a cardinal direction, dispatching either all-butone unit or exactly half of the cell’s units to the neighboring
cell. Players may also pass, leaving the board unchanged.
Combat is resolved by subtraction. If the destination is
empty, the dispatched units simply move there. If it is held
by an enemy army, the two stacks cancel one-for-one and
whichever side is larger survives with the remaining difference,
taking ownership of the cell (ties leave the cell with its previous owner). The win condition is to capture the opponent’s
general: move an army onto the general’s cell and win the
resulting combat.
E. Team and Free-for-All Variants
The same mechanics scale to multi-player formats with two
natural modifications. In free-for-all with N players, capturing
another player’s general transfers all of their cells to the captor
along with half of their total army, and the captured general is
converted into a regular castle. The last general standing wins.
In team play (2v2), moving onto an ally-owned cell transfers
the cell’s ownership to the mover while pooling the ally’s units
there into the moving stack, rather than subtracting them as
enemy units would. Allies share the win/loss condition: the
team loses when both of its generals have been captured.
F. Strategic Complexity
Several interacting mechanics give G ENERALS . IO its strategic depth. Fog of war injects persistent uncertainty: a player
must infer the opponent’s general location, army composition,
and intent from local observations and the global scoreboard.
Deception emerges naturally: feints toward one flank can mask
a real attack elsewhere, and a player can route an army around
the opponent through the fog and strike their general from
behind once it is left undefended. Tempo is central: capturing
territory just before the 50-turn reinforcement tick yields a
disproportionate payoff, while over-expanding leaves the army
too thin to repel a focused attack. Snowballing compounds
early advantages, since each captured cell contributes to future
production, so small early mistakes can cascade into gamedeciding asymmetries. Capturing a castle is the clearest instance of a longer-horizon investment: it yields a permanent
boost to production, but the army spent on the capture leaves
the player materially weaker for a stretch of turns, so the agent
must time the investment to a window when the opponent
cannot exploit the gap.


## Page 4

4

(a)

(b)

(c)

Fig. 2: Three views of the same game state: (a) perfect-information view; (b) the red player’s view; (c) the blue player’s view.
Crowns mark bases; numbers are unit counts.

108

NumPy, CPU (64 threads)
JAX, CPU (64 threads)
JAX, one H200 GPU

Fig. 3: The in-game scoreboard, exposing each player’s total
land (owned-cell count) and total army for the current turn.

Frames per second

107

42.8M

684k

106

105
8.8k

104

103

G. JAX Environment
Prior research on G ENERALS . IO has relied either on a nonvectorizable bot-integration framework [15] or on a NumPybased vectorized environment coupled to a PyTorch training
stack [17], the latter reporting around 3,500 frames per second
with 12 parallel environments on a 12-core CPU. Throughout
this paper, one frame is one environment advanced by one
game turn; a batched call that advances N environments by
one turn therefore counts as N frames, and in self-play each
frame yields one training sample per player. We reimplement
the environment, the rollouts, and the training loop in JAX, so
that the entire pipeline can be jit-compiled end-to-end and
dispatched to a GPU as a single graph. Observations, rewards,
fog-of-war masking, army production, combat resolution, and
the spawn-distance curriculum are all expressed as pure functions over a flat PyTree of game state.
a) Throughput: Fig. 4 plots frames per second against
the number of parallel environments for three configurations:
the prior NumPy simulator [17] and ours on the same 64thread CPU node, and ours on a single NVIDIA H200 GPU
(the NumPy simulator cannot run on a GPU). Both simulators
receive uniformly random actions; the prior simulator runs
one process per thread, and ours is swept until throughput
saturates. On identical hardware the JAX implementation is
about 78× faster at saturation (684k versus 8.8k frames per
second); on one H200 it reaches 42.8M frames per second
at 218 parallel environments, roughly 4,900× the CPU peak

21

23

25

27

29

211

213

215

217

Parallel environments

Fig. 4: Simulator throughput against the number of parallel
environments (both axes logarithmic). One frame is one environment advanced by one turn. The prior NumPy simulator [17] and our JAX simulator are measured on one CPU
with 64 threads (median of three runs); the JAX simulator is
also measured on one H200 GPU. Peak values are annotated.

of the prior simulator. The two-player game is the fastest
configuration; 2v2 and four-player free-for-all run at 18.6M
frames per second on the same GPU. Hardware, software
versions, and the complete measurements are given in Sec. SV of the supplementary material; the benchmark scripts are
released with the environment.
b) Correctness: The simulator is validated in three ways,
detailed in Sec. S-VI of the supplementary material: a suite of
145 unit and property tests covering every rule of the game;
replay of 10,000 ranked games, drawn at random from the
deployment window until September 20, 2026, all of which
replay perfectly against the version of the game live on that
date, meaning that the simulated board agrees with the game’s
own engine on every cell of every turn; and the agent’s record
over more than a thousand rated games on the live server,
played through the same observation pipeline.


## Page 5

5

TABLE I: Network hyperparameters.
Parameter

Value

Depth
Embedding dimension
Feedforward dimension
Attention heads
Total parameters

7
448
1344
8
15.35M

c) Interface: The environment exposes the same observation and action interface for the 1v1, 2v2, and free-for-all
formats. The action space is H × W × 9 per player in every
mode (a per-cell choice of pass, or one of two move types,
send all but one unit or send half, in each of the four cardinal
directions), and the observation tensor encodes the agent’s
view of the board (Sec. S-I of the supplementary material).
All learning results in this paper are for 1v1; learning in the
team and free-for-all modes is future work.
V. AGENT
This work introduces an AI for G ENERALS . IO trained
from random initialization by self-play reinforcement learning,
without human demonstrations and without hand-designed
reward shaping. Both players are controlled by the same
network with the same parameters, and every self-play game
contributes both players’ transitions to the update; the opponent is the current iterate. Games that reach 2,048 turns
are truncated with reward 0 to both players and counted as
draws in evaluation. The remainder of this section describes
the components of the agent.
A. Network Architecture
Fig. 5 shows the overall architecture. The policy is parameterized by a transformer torso. The environment produces
a feature tensor o ∈ RC×H×W , where H and W are the
grid’s height and width and C = 38 channels encode the
current observation together with a memory augmentation
(for example, the location of the opponent’s base once it has
been spotted). The spatial tensor is split into 3 × 3 patches,
and each patch is embedded into a single input token. Two
additional non-spatial tokens carry global temporal statistics
rather than per-cell features: a 512-step sliding window of
the opponent’s total army count and a matching window of
their total land count, each projected by an MLP into a single
token. These trajectories let the agent infer what the opponent
is doing behind the fog of war, whether they are expanding or
consolidating, from the way the scoreboard totals evolve.
Value and policy heads sit on top of the torso; the policy
head produces an H × W × 9 distribution that, for each source
cell, assigns a probability to each of nine actions: pass, or
one of two move types (send all but one unit or send half)
in each of the four cardinal directions (1 + 2 × 4 = 9).
Transformer hyperparameters are listed in Table I; Sec. S-I
of the supplementary material gives the observation-channel
layout.

B. Training Objective
Our training objective is a PPO loss, combining the onpolicy policy-gradient surrogate J(θ) of Section III with an
entropy bonus and a value-function loss:
L(θ) = −J(θ) − α H(πθ ) + β Lvalue (θ),

(2)

where H(πθ ) is the policy entropy. The entropy bonus encourages exploration and keeps the policy from collapsing
prematurely onto narrow strategies. We also experimented with
regularizing toward several non-parametric heuristic policies
in place of the entropy bonus, but observed no improvement,
so we kept plain entropy for simplicity. Adding a further KL
regularizer toward the previous iterate KL(πθ ∥ πold ) would
recover magnetic mirror descent [12]; we omit it, which
saves one forward pass through πold per minibatch and in
our experiments leaves training stable. For Lvalue we use the
categorical HL-Gauss value loss of Farebrother et al. [21].
C. Spawn-Distance Curriculum
In full-size G ENERALS . IO, the minimum BFS distance
between the two generals is constrained to be at least 17 steps,
and training directly in this regime is not effective: a randomly
initialized policy rarely stumbles onto capturing the opponent’s
base, so the win/loss signal is too sparse to bootstrap learning.
We therefore run a curriculum over spawn distance: the BFS
distance between the two generals is drawn from a window
that starts at 2–6 cells and widens over five stages (4–8, 6–13,
11–17, and finally 17–28). A stage advances when the current
greedy policy wins at least 60% of 512 evaluation games
against an opponent that plays uniformly random moves.
D. Exponential Moving Average
We accumulate the policy parameters over the course of
training into an EMA θ̄t = τ θ̄t−1 + (1 − τ )θt , as Sokota et
al. [11] also do. Training gradients act on θ; at deployment we
evaluate θ̄. Our intuition is twofold: the average smooths out
the abrupt changes that a single training iteration makes to the
policy, and because it spans a longer stretch of training (with
τ = 0.999, roughly the last thousand iterations), it retains
behaviour against opponents that the current iterate has since
stopped meeting in self-play, which should make the deployed
policy robust to a wider range of opponents. Section VII-A
measures the difference between θ̄ and θ.
E. Top-Advantage Filtering
Inspired by Sokota et al. [11], we train on only a fraction k
of the transitions of each rollout batch, those with the largest
advantage magnitude. After computing the advantages with
generalized advantage estimation [22] we normalize them over
the whole batch, rank the transitions by |Ât |, and keep the
top fraction k. All three terms of Eq. (2) are computed on the
kept transitions only, with the minibatch size unchanged, so an
iteration takes a fraction k of the optimizer steps of training
on the whole batch. Because the ranking is by magnitude,
negative-advantage transitions are kept and the filter does not
push the policy toward the selected actions. The final agent
uses k = 25%; Section VII-B sweeps k.


## Page 6

6

+

+

Fig. 5: The environment observation is spatially sliced into 3 × 3 patches and linearly projected into tokens. Alongside these,
two time series of land and army counts are each projected by an MLP into the token space. All tokens pass through the
transformer and are then consumed by a value head that predicts a win-probability distribution and a policy head that produces
a distribution over all possible actions.

VI. E VALUATION

A. Prior Bots
Two prior bots play on the public ladder: the heuristic agent
Human.exe and the learned agent zero v3.
a) Human.exe [25]: A rule-based agent that tries about
thirty plans in a fixed priority order each turn and plays the
first that applies. Its planners use prize-collecting Steiner trees
for gathering army, min-cost flow over regions of contiguous
tiles for expansion, and knapsack optimization to combine
candidate paths within a turn budget; engagements are resolved
by an intercept planner over chokepoints. A belief state tracks
armies that entered the fog along several candidate routes
and infers hidden tile counts, army totals, and the general’s

125

Official end-of-week stars

Our agent
Best other player

120
115
110
105
100

/6
44

/5
44

/4
44

/3
44

/2
44

/1
44

0

/9

/1
43

43

/8
43

/7

95

43

We evaluate the agent on the public 1v1 ladder of
G ENERALS . IO, where the matchmaker assigns rated games
against the community, including the leading human players
and the strongest prior bots. The site rates players with
OpenSkill [23], a Bayesian rating system in the TrueSkill [24]
family that models each player’s skill as a Gaussian with
mean µ and uncertainty σ, and displays the conservative rating
µ − 3σ as stars: a lower bound on the skill estimate that
rises as a player’s games accumulate and σ shrinks. We report
four records: the official weekly standings, ratings recomputed
from every ranked game played on the ladder in a two-month
window, the agent’s own games in that window, and its headto-head records against the strongest humans and the prior
bots.

Season / week

Fig. 6: Official end-of-week standings for the ten weeks that
overlap the agent’s two-month deployment: our agent (red) is
first in all ten, blue is the best other player. The dotted line
separates the seasons.

location from scoreboard changes and the points where armies
reappear.
b) zero v3 [17]: A convolutional U-Net trained by
behavior cloning, PPO self-play with potential-based reward
shaping, and population-based self-play with three models. It
reaches the public ladder’s top 25 and wins 54.8% of 529
games against Human.exe.


## Page 7

7

B. Protocol
We deployed the EMA parameters of the final run on
the ladder for a two-month window under two accounts,
Average Joe4 and L_7d_gae90_30k_ema5 , with the
same checkpoint throughout (two accounts to gather games
at double rate). A laptop CPU ran the public client at the
game’s pace of one action per 0.5-second tick (Sec. S-VIII).
The official standings are the site’s end-of-week tables for
the ten weeks of the deployment. Because the site’s displayed
rating depends on a hidden uncertainty parameter (σ) that
is not part of the public record, we collected every ranked
game played on the ladder in the window and recomputed
Elo and OpenSkill ratings for all players from a common start
(Sec. S-IX). The agent’s own record in the window holds 1,147
rated games; games between our two accounts and unrated
custom games are excluded, except for a custom series against
zero v3. Every game is publicly recorded, and all replays
are released with the code (Sec. S-VIII).

TABLE II: Recomputed ratings over the window. Lead: margin
over the strongest other player. Pall , P100 : chance that another
player is rated at least as high, among all players and among
the 571 with at least 100 games. For Elo we estimate it
by resampling whole days of the ladder; OpenSkill gives it
directly (Sec. S-IX). Bold: below 5%.

4 Replays: https://generals.io/profiles/Average%20Joe
5 Replays: https://generals.io/profiles/L_7d_gae90_30k_ema

Lead

Pall

P100

Elo, K = 10
Elo, K = 20
Elo, K = 40
OpenSkill, τ = 0
OpenSkill, τ = 1/12
OpenSkill, τ = 1/6

154
137
156
8.8 µ
10.7 µ
13.2 µ

0.3%
6%
25%
–
–
–

0.2%
3%
11%
2.3%
1.2%
0.7%

TABLE III: The agent’s rated games in the window by
opponent rating (human opponents), its games against the two
strongest humans over all their accounts, and its games against
the prior bots. LB: one-sided 95% Clopper–Pearson lower
bound on the win rate.

C. Results
a) Official standings: The agent is first in every one of
the ten weekly standings that overlap its deployment (Fig. 6),
by 2.7 to 20.4 stars over the best other player; its stars peak at
121.9, and the highest value any other player reaches in these
snapshots is 107.9. The snapshots are one longitudinal record,
not ten independent tests.
b) Recomputed ratings: Over the 173,776 ranked games
of the window among 14,616 players (alternate accounts
merged where the owner confirmed them), we recompute
chronological Elo and OpenSkill ratings from a common start
(Sec. S-IX). The agent is first under every rating and setting;
Table II gives its lead and the chance that another player is
rated at least as high. K sets how many recent games a rating
reflects, about 400/K; K = 10 is FIDE’s value for established
players rated 2,400 and above [26], [27]. Across the whole
window the agent is the strongest player on the ladder under
every rating system and setting, with over 95% confidence in
five of the six.
c) Own games: In the window the agent wins 946 of
1,147 games (82.5 ± 2.2%), including 69.6% against humans
rated 100 and above (Table III); against every opponent-rating
band its 95% lower bound exceeds 50%.
d) Top players and prior bots: Against the two highestrated humans, over all their accounts, we extend the record
past the window to 2026-09-20. The agent is 189–67 against
Mithraaaa, regarded by the community as the best player
of all time (one-sided binomial p < 10−14 ), and 32–18
against shimatetsu (p = 0.032); the two share the highest
rating any human reached on the ladder in the window. Of
these games, 7 and 8 were played after the window with the
same checkpoint. Against the prior bots it is 13–0 against
Human.exe in rated games and 22–1 against zero v3 in
custom games; the one loss was a connection failure on our
side (Sec. S-VIII).

Rating

Opponents

Games

W

L

Win

95% LB

Rated ≥ 100
Rated 90–99
Rated 80–89
Rated < 80
All humans

158
330
235
346
1,069

110
48
263
67
198
37
306
40
877 192

69.6%
79.7%
84.3%
88.4%
82.0%

63
75
79
85
79

shimatetsua,d
Mithraaaab,d

50
256

32
189

18 64.0%
67 73.8%

51
68

Human.exe
zero v3 (custom)c

13
23

13
22

0
1

79
80

100%
95.7%

a

shimatetsu, Reisen. b Mithraaaa, Sinyth, Perihelion.
The loss was a connection failure on our side.
d
To 2026-09-20; 8 and 7 games after the window (Sec. S-VIII).
c

Taken together, the four records above—first in every official standing, first under every recomputed rating, ahead of
every rating interval of the field, and significantly ahead of
each of the two strongest humans—are the sense in which we
call the agent superhuman.
VII. A BLATIONS
We isolate several design choices from Section V: the
deployment policy (Section VII-A), the top-advantage filtering fraction (Section VII-B), and the reward signal (Section VII-C). We additionally report robustness to learningrate and entropy-coefficient schedules (Section VII-D) and an
analysis of one attention head (Section VII-E). All local Elo
values in this section come from round-robin tournaments: the
checkpoints compared in a figure play every other checkpoint
in that figure in both seats, and a single Elo fit per figure places
them on one scale (Sec. S-VII of the supplementary material).
A. Exponential Moving Average
Across larger-scale experiments we ran during development,
the EMA of the policy parameters was stronger at inference
than the corresponding last iterate (Fig. 7). On each of our
three large-scale runs, the EMA plays the last iterate of the


## Page 8

8

1e-4

Learning rate

6e-5
4e-5
2e-5
0

1600
0.03

Elo

Entropy coefficient

0.04
8e-5

0.02
0.01

1400

1200

0.00
0

10k

20k

30k

0

10k

Iteration

20k

30k

0

Iteration

10k

20k

30k

Iteration

Fig. 9: Relationship between different schedules and Elo. Left: learning-rate schedules—power-law decays (blue, red) and a
linear decay (yellow). Middle: entropy-coefficient schedules—power-law decays (blue, yellow) and a linear decay (red). Right:
local Elo of the three runs, from a round-robin among their checkpoints.

200

EMA lead (Elo)

200

150

0

100
−200
50
−400
0
0

10k

20k

30k

40k

10k

Iteration

20k

30k

40k

Iteration

Fig. 7: Elo lead of the EMA parameters over the last iterate
of the same run at the same iteration, from 500 direct games
per point: mean over the three large-scale runs (line) and the
range across them (band). Left: every 1,000 iterations from
1,000 to 39,000. Right: the same from 5,000 on.

2000

Elo

1750
1500

Top 25%
Top 50%
Top 75%
Top 100%

1250
1000
5

10

15

20

Wall-clock training time (h)

25

2k

4k

6k

8k

Iteration

Fig. 8: Top-advantage filtering ablation: tournament Elo of
the checkpoints taken every four hours of training, against
wall-clock time (left) and against iterations (right). Mean ±
standard error over five seeds per setting; small markers mark
each run’s final checkpoint. Filtering is ahead at equal wallclock time and level at equal frames.

same iteration in 500 games, every 1,000 iterations up to
39,000 (Sec. S-VII). For the first few thousand iterations the
EMA is behind. With decay 0.999 it averages over roughly the
last 1,000 iterations, so early in training it still carries much
of the weak parameters of the first iterations, including the
initial ones and those learned on the first curriculum stages; the
weight of the initialization, 0.999t , is still a third at iteration

1,000. From 4,000 iterations on, the EMA is ahead at every
checkpoint of every run, by 65 Elo on average. The lead
shrinks as training goes on but remains significant: at 39,000
iterations the EMA is still 32 Elo ahead (one-sided sign test
over its 1,500 games, p < 10−3 ). We find it notable that prior
large-scale self-play work on StarCraft II [5], Dota 2 [6], or
Stratego [4] does not discuss parameter EMA as a way to
improve the deployed policy, although it costs almost nothing
to add; the one exception we are aware of is Sokota et al. [11].
Understanding when and why parameter EMA helps in selfplay RL, whether it is a generic stabilizer or specific to certain
regimes, is a natural question for future work.

B. Top-Advantage Filtering
We ablate the top-advantage filter of Section V-E by sweeping the retained fraction k (25, 50, 75, 100%) with five seeds
per setting, 24 hours on one H200 each. From every run we
take the checkpoints at 4, 8, . . . , 20 hours and the final one,
and rate all 120 in one round-robin (Sec. S-VII). Fig. 8 plots
the mean and standard error across seeds against wall-clock
time (left) and against iterations (right); an iteration consumes
the same number of environment frames in every setting, so
the right panel compares equal frame budgets.
Filtering helps significantly at equal wall-clock time: after
24 hours the filtered runs end 150 to 250 Elo above the
unfiltered ones, and 13 of the 15 filtered runs end above every
unfiltered run (one-sided rank-sum test over seeds, p = 0.002).
Per environment frame, the settings learn about equally fast
(Fig. 8, right). The gain comes from cheaper iterations. Many
frames come from positions whose outcome is already decided, where advantages are near zero; the filter drops them,
so an iteration takes a fraction k of the optimizer steps and
the time saved goes into fresh rollouts of the improved policy.
In 24 hours, k = 0.25 completes twice as many iterations as
k = 1. We do not claim that k = 0.25 is the best setting; on
its own it is not significant (p = 0.08, as one seed ends low).
We chose it for the final agent because it was the strongest
setting in our development runs and three of its five seeds here
end above every other run. Sec. S-II gives every setting and
seed.


## Page 9

9

Fig. 10: Value-token attention from head 4 of layer 5 (zero-indexed) at four snapshots from a single self-play game (t =
1, 44, 55, 233), shown alongside the player-0 board view. Each attention cell represents a 3 × 3 board patch. Attention initially
forms a broad spatial band, narrows after first contact, and concentrates on the opponent general’s patch after its location is
revealed (star).

C. Reward Shaping
The previous state of the art, zero v3 [17], was trained
with potential-based reward shaping [28]. Its authors motivate
shaping by the long episodes and their compute budget,
and report that without it self-play converged to an overly
aggressive, exploitable strategy; the shaped agent won 71.9%
of games against the unshaped one. Our agent is trained on the
sparse win/loss reward alone and reaches superhuman play,
although its self-play games are long, about 730 turns on
average. In our setting the reward needs no hand-designed
game knowledge, even at this episode length.
In our experiments, shaping does speed up early training.
In a controlled ablation with four seeds per reward on one
GPU each (Sec. S-VII, Fig. S.2), the shaped runs lead by 150
Elo on average after 24 hours of training. From there the lead
decreases with further training, to 90 Elo after 48 hours, when
the best sparse run is rated above two of the four shaped runs.
The final agent trains on roughly an order of magnitude more
frames than this ablation, and we hypothesize that with more
frames, from longer training on more GPUs, the advantage of
shaping narrows further.
D. Schedule Sensitivity
Rudolph et al. [10] report that carefully tuned policygradient methods are comparable to or better than CFR, fictitious-play-, and PSRO-based methods across a range
of imperfect-information games. Building on that, Sokota et
al. [11] claim that the specific annealing schedules of the
learning rate and the entropy coefficient were critical for

TABLE IV: Attention of head 4, layer 5 over 2,048 self-play
games, by game phase: the fraction of turns on which the
attention peak lies on the opponent general’s patch, the fraction
on which it lies within one patch of it, and the mean distance
in patches (Chebyshev) from the peak to the general’s patch.
Phase
Before contact
Contact, general unseen
General revealed

On patch

Within one

Dist. (patches)

3%
32%
94%

23%
79%
99%

3.1
1.1
0.1

smooth training dynamics. Over the three schedule pairs we
tested, one run each, combinations of power-law and linear
decays for both the learning rate and the entropy coefficient
reach comparable local Elo (Fig. 9). We suspect that the shape
of a schedule matters less than its range: in our experiments,
annealing the learning rate from 10−4 to about 2 × 10−5
was safe. This evidence covers the three schedules shown;
a broader sensitivity analysis remains for future work.
E. Attention Head Analysis
We were curious whether anything interpretable could be
extracted from a trained policy, in particular whether individual
attention heads attach to game-state features that match a
human’s notion of what matters. The first-order answer is no:
representations are largely distributed, and most heads lack
clean interpretability. We also noticed that when the game state
changes qualitatively (e.g., first contact with an enemy unit,
first castle capture), the apparent function of many heads shifts.


## Page 10

10

However, one head shows a spatial pattern consistent with a
learned belief over the opponent’s general location: attention
from the value token to spatial patches in head 4 of layer 5
(Fig. 10). Each patch represents a 3 × 3 block of board cells.
The figure illustrates how this pattern develops during one selfplay game. At t = 1, attention forms a broad band around the
agent’s starting position, consistent with the map-generation
constraint that generals spawn at least 17 BFS steps apart. At
t = 44, after first contact with the enemy, attention concentrates into roughly a third of the map, with three prominent
candidate regions. At t = 55, without further sightings of the
opponent, attention becomes more concentrated around one
candidate patch. One possible interpretation is that the absence
of an attack provides evidence against the closer candidates: an
opponent starting there could already have reached the agent.
At t = 233, once the opponent’s general is directly observed,
attention concentrates on the patch containing its location.
We quantify this over 2,048 self-play games (1.5 million
turns): at every turn we compare the peak of this head’s
attention over the 8 × 8 patches with the opponent’s true
general, split by whether the player has met the enemy and
whether the general has been revealed (Table IV). Once contact
is made and while the general is unseen, the peak is on
the correct patch on 32% of the turns and within one patch
on 79% (a uniformly random guess among the 64 patches
would give 1.6% and 12%), improving with time since contact.
Ranked by the average probability their attention places on the
general’s patch, this head is first of the 56 heads in the network.
These localization results support interpreting the head as
representing plausible general locations; they do not establish
its causal role in the policy. Scripts, data, and animations of
100 games are released with the code.
VIII. C ONCLUSION
In this work we have shown that, given enough compute, a
self-play policy-gradient learner reaches superhuman play in
G ENERALS . IO without human demonstrations, reward shaping
or population-based self-play: over a two-month deployment
our agent held the top of the public 1v1 ladder, led every
recomputed rating, and beat the strongest humans and prior
bots. Two inexpensive additions made a measurable difference: an EMA of the parameters gives the stronger policy at
deployment, and top-advantage filtering doubles the iterations
completed in a fixed training time. We release the training code
and a JAX-native simulator that also supports 2v2 and freefor-all play; learning in these team and multi-player settings
is left for future work.
R EFERENCES
[1] D. Silver, T. Hubert, J. Schrittwieser, I. Antonoglou, M. Lai, A. Guez,
M. Lanctot, L. Sifre, D. Kumaran, T. Graepel, T. Lillicrap, K. Simonyan,
and D. Hassabis, “A general reinforcement learning algorithm that
masters chess, shogi, and Go through self-play,” Science, vol. 362, no.
6419, pp. 1140–1144, 2018.
[2] M. Moravčík, M. Schmid, N. Burch, V. Lisý, D. Morrill, N. Bard,
T. Davis, K. Waugh, M. Johanson, and M. Bowling, “DeepStack: Expertlevel artificial intelligence in heads-up no-limit poker,” Science, vol. 356,
no. 6337, pp. 508–513, 2017.

[3] N. Brown and T. Sandholm, “Superhuman AI for heads-up no-limit
poker: Libratus beats top professionals,” Science, vol. 359, no. 6374,
pp. 418–424, 2018.
[4] J. Perolat, B. De Vylder, D. Hennes, E. Tarassov, F. Strub, V. de Boer,
P. Muller, J. T. Connor, N. Burch, T. Anthony, S. McAleer, R. Elie, S. H.
Cen, Z. Wang, A. Gruslys, A. Malysheva, M. Khan, S. Ozair, F. Timbers,
T. Pohlen, T. Eccles, M. Rowland, M. Lanctot, J.-B. Lespiau, B. Piot,
S. Omidshafiei, E. Lockhart, L. Sifre, N. Beauguerlange, R. Munos,
D. Silver, S. Singh, D. Hassabis, and K. Tuyls, “Mastering the game of
Stratego with model-free multiagent reinforcement learning,” Science,
vol. 378, no. 6623, pp. 990–996, 2022.
[5] O. Vinyals, I. Babuschkin, W. M. Czarnecki, M. Mathieu, A. Dudzik,
J. Chung, D. H. Choi, R. Powell, T. Ewalds, P. Georgiev et al.,
“Grandmaster level in StarCraft II using multi-agent reinforcement
learning,” Nature, vol. 575, no. 7782, pp. 350–354, 2019.
[6] C. Berner, G. Brockman, B. Chan, V. Cheung, P. D˛ebiak, C. Dennison,
D. Farhi, Q. Fischer, S. Hashme, C. Hesse et al., “Dota 2 with large
scale deep reinforcement learning,” arXiv preprint arXiv:1912.06680,
2019.
[7] J. Heinrich and D. Silver, “Deep reinforcement learning from self-play in
imperfect-information games,” arXiv preprint arXiv:1603.01121, 2016.
[8] H. B. McMahan, G. J. Gordon, and A. Blum, “Planning in the presence
of cost functions controlled by an adversary,” in Proceedings of the
20th International Conference on Machine Learning (ICML), 2003, pp.
536–543.
[9] M. Lanctot, V. Zambaldi, A. Gruslys, A. Lazaridou, K. Tuyls, J. Pérolat,
D. Silver, and T. Graepel, “A unified game-theoretic approach to
multiagent reinforcement learning,” in Advances in Neural Information
Processing Systems (NeurIPS), 2017, pp. 4190–4203.
[10] M. Rudolph, N. Lichtlé, S. Mohammadpour, A. Bayen, J. Z. Kolter,
A. Zhang, G. Farina, E. Vinitsky, and S. Sokota, “Reevaluating policy
gradient methods for imperfect-information games,” in International
Conference on Learning Representations (ICLR), 2026.
[11] S. Sokota, E. Vinitsky, H. Hu, Z. Fan, J. Z. Kolter, and G. Farina,
“Scalable decision-making for games of imperfect information,” Nature,
vol. 658, no. 8134, pp. 55–59, 2026.
[12] S. Sokota, R. D’Orazio, J. Z. Kolter, N. Loizou, M. Lanctot,
I. Mitliagkas, N. Brown, and C. Kroer, “A unified approach to reinforcement learning, quantal response equilibria, and two-player zerosum games,” in International Conference on Learning Representations
(ICLR), 2023.
[13] M. Zinkevich, M. Johanson, M. Bowling, and C. Piccione, “Regret
minimization in games with incomplete information,” in Advances in
Neural Information Processing Systems (NeurIPS), 2007, pp. 1729–
1736.
[14] G. W. Brown, “Iterative solution of games by fictitious play,” in Activity
Analysis of Production and Allocation, T. C. Koopmans, Ed. New York:
Wiley, 1951, pp. 374–376.
[15] A. Bhatia, A. Davis, S. Ghosh, and G. Sukthankar, “Generally Genius:
A Generals.io agent development and data collection framework,” in
Proceedings of the AAAI Conference on Artificial Intelligence and
Interactive Digital Entertainment, vol. 19, no. 1, 2023, pp. 400–406.
[16] H. Xu, K. Paster, Q. Chen, H. Tang, P. Abbeel, T. Darrell, and S. Levine,
“Hierarchical deep reinforcement learning agent with counter self-play
on competitive games,” 2018, withdrawn ICLR 2019 submission.
[Online]. Available: https://openreview.net/forum?id=HJz6QhR9YQ
[17] M. Straka and M. Schmid, “Artificial generals intelligence: Mastering Generals.io with reinforcement learning,” arXiv preprint
arXiv:2507.06825, 2025.
[18] E. A. Hansen, D. S. Bernstein, and S. Zilberstein, “Dynamic programming for partially observable stochastic games,” in Proceedings of the
AAAI Conference on Artificial Intelligence, 2004, pp. 709–715.
[19] J. Schulman, F. Wolski, P. Dhariwal, A. Radford, and O. Klimov, “Proximal policy optimization algorithms,” arXiv preprint arXiv:1707.06347,
2017.
[20] R. S. Sutton and A. G. Barto, Reinforcement Learning: An Introduction,
2nd ed. Cambridge, MA: MIT Press, 2018.
[21] J. Farebrother, J. Orbay, Q. Vuong, A. A. Taïga, Y. Chebotar, T. Xiao,
A. Irpan, S. Levine, P. S. Castro, A. Faust, A. Kumar, and R. Agarwal,
“Stop regressing: Training value functions via classification for scalable
deep RL,” in Proceedings of the 41st International Conference on
Machine Learning (ICML), 2024, pp. 13 049–13 071.
[22] J. Schulman, P. Moritz, S. Levine, M. Jordan, and P. Abbeel, “Highdimensional continuous control using generalized advantage estimation,”
in International Conference on Learning Representations (ICLR), 2016.


## Page 11

11

[23] V. Joshy, “OpenSkill: A faster asymmetric multi-team, multiplayer
rating system,” Journal of Open Source Software, vol. 9, no. 93, p.
5901, 2024. [Online]. Available: https://doi.org/10.21105/joss.05901
[24] R. Herbrich, T. Minka, and T. Graepel, “TrueSkill: A Bayesian skill
rating system,” in Advances in Neural Information Processing Systems
(NeurIPS), 2006, pp. 569–576.
[25] EklipZ, “generals-bot,” 2026, Accessed: Oct. 18, 2026. [Online].
Available: https://github.com/EklipZgit/generals-bot
[26] FIDE, “FIDE rating regulations effective from 1 March 2024,” 2024,
Accessed: Oct. 18, 2026. [Online]. Available: https://handbook.fide.
com/chapter/B022024
[27] A. E. Elo, The Rating of Chessplayers, Past and Present. New York:
Arco, 1978.
[28] A. Y. Ng, D. Harada, and S. J. Russell, “Policy invariance under
reward transformations: Theory and application to reward shaping,” in
Proceedings of the 16th International Conference on Machine Learning
(ICML), 1999, pp. 278–287.
[29] R. C. Weng and C.-J. Lin, “A Bayesian approximation method for
online ranking,” Journal of Machine Learning Research, vol. 12, no. 9,
pp. 267–300, 2011. [Online]. Available: https://www.jmlr.org/papers/
v12/weng11a.html
[30] Generals.io, “Generals.io version history,” Accessed: Sep. 16, 2026.
[Online]. Available: https://generals.io/versions


## Page 12

12

S UPPLEMENTARY M ATERIAL
2000

The environment exposes a feature tensor with C = 24 +
2Hhist channels, where Hhist is the per-cell delta history length
(default 7, giving C = 38 channels). All channels are (H, W )
spatial maps; scalar quantities are broadcast across the grid,
and cells outside the playable area are padded with mountain
tokens. Channels 0–3 and 9–13 are instantaneous (read from
the current step); channels 4–8 and 20–21 are persistent
memory accumulated across the episode; channels 16–19
are scalar game-state statistics broadcast to every cell; and
channels 24 onward stack per-cell army-count deltas over the
last Hhist steps. On top of the spatial channels, the transformer
also consumes two non-spatial temporal tokens encoding the
opponent’s army-total and land-count time series over a 512step sliding window; these are prepended as summary tokens
alongside the value token.
a) Memory update rules: The persistent channels are
maintained per player by an observation state that is reset to
zero when a game ends. Channel 4 (seen) is the running
union of the 8-neighbourhood of the player’s cells; channel
5 (enemy_seen) the running union of the 8-neighbourhood
of visible opponent cells; channels 6–8 the running unions of
visible generals, castles, and mountains. Channel 20 holds the
opponent army count last observed at a cell and keeps it while
the cell is fogged; channel 21 holds log(1 + ∆t)/5 with ∆t
the steps since that observation, reset to 0 whenever the cell is
visible. Channels 24–37 hold the per-cell differences of own
and opponent army counts over the last seven steps. The two
temporal tokens are sliding windows of the last 512 values of
the opponent’s army and land totals.
b) Padding and variable map sizes: Training maps are
17–23 cells on a side and every observation is padded to 24 ×
24. Padding cells are marked as mountains once they have
been within sight and as structures in fog before that, so the
board edge behaves like any other terrain the player has or has
not yet seen; scalar channels are broadcast into the padding.
c) Action masking: The environment provides a validity
mask over source cell and direction: a move is valid when
the source is owned by the player, holds at least two units,
and the destination is on the board and not a mountain. The
mask is applied to the policy logits as a large negative offset,
identically for the all-units and the half-units move type;
passing is always allowed. The value token attends to the
unmasked board.

1750

Elo

S-I. O BSERVATION S PACE

1500

Top 25%
Top 50%
Top 75%
Top 100%

1250
1000
5

10

15

20

24

2k

Wall-clock training time (h)

4k

6k

8k

Iteration

Fig. S.1: Every run of the filtering ablation (five seeds per
setting): the checkpoints taken every four hours and the final
one, against wall-clock time (left) and iterations (right), from
the same round-robin as Fig. 8.

one another. Every iteration consumes 262,144 environment
frames per device (512 parallel environments × 512 turns),
yielding 524,288 player transitions from both seats before
filtering. These counts are independent of the retained fraction,
so the iteration axis is proportional to frames. The equalframe block of the table takes each run’s checkpoint nearest
to iteration 4,400, the last iteration the unfiltered runs reach
(4,400 for 100%, 4,500 for 75%, 4,500–4,600 for 50%, 4,600–
4,700 for 25%). At equal frames 50% and 75% are ahead of
100% by about 100 and 80 Elo (within two standard errors of
the difference), and 25% splits into three seeds about 200 Elo
ahead and two, seeds 45 and 46, still on the early plateau at
that iteration; they leave it after about 20 and 16 hours. A 25%
iteration takes about 9 seconds of wall-clock time and a 100%
iteration about 20, because the optimizer takes 128 steps per
iteration on the kept quarter and 512 on the full batch; this is
where the wall-clock gain comes from. The 25% setting is the
most variable across seeds: two seeds start late, and one of
them still ends below every unfiltered run, while three seeds
end above every other run of the sweep.
S-III. N ETWORK H EADS
A single learned value token is prepended to every observation alongside the spatial patch tokens and the two temporal
history tokens. The value head is a linear projection of this
value token followed by a softmax over HL-Gauss bins. The
policy head takes only the tokens corresponding to cells of
the game grid and linearly projects each into a 9-logit vector,
yielding the H × W × 9 action distribution.

S-II. T OP -A DVANTAGE F ILTERING : P ER -S EED R ESULTS
Table S.II lists every run of the filtering ablation of Sec. VIIB and Fig. S.1 shows the runs individually, from the same
wall-clock-aligned round-robin as Fig. 8. After 24 hours the
unfiltered runs end at 1,748 ± 29 Elo (mean ± standard
deviation over seeds) and the filtered settings 150 to 250 Elo
higher. The difference is significant for 50% and 75% (onesided Wilcoxon rank-sum test over seeds, p = 0.004 and
0.008) and for the fifteen filtered runs together (p = 0.002);
25% alone reaches p = 0.08, as one of its seeds ends below the
unfiltered runs. The three filtered settings are within noise of

S-IV. H YPERPARAMETERS
Table S.III lists the training hyperparameters used in the
reported runs.
S-V. S IMULATOR T HROUGHPUT
This section gives the measurements behind Fig. 4 of
the main paper and the protocol used to obtain them. The
benchmark scripts, SLURM job files, and raw results are
released with the environment under paper/benchmarks/.


## Page 13

13

TABLE S.I: Observation channels. Indices assume Hhist = 7.
Index

Name

Encoding

0
1
2
3
4

armies
own_army
enemy_army
neutral_army
seen

5
6
7
8
9
10
11
12
13
14
15
16
17
18
19
20

enemy_seen
generals
castles
mountains
neutral_cells
owned_cells
opponent_cells
fog_cells
structures_in_fog
timestep
timestep_mod50
own_land_count
own_army_count
opp_land_count
opp_army_count
last_enemy_army_seen

21

last_enemy_army_age

22
23
24–30
31–37

coord_x
coord_y
own_army_delta
enemy_army_delta

Raw army count on each visible cell (0 if fogged).
Army count on cells owned by the agent; 0 elsewhere.
Army count on cells owned by the opponent; 0 elsewhere.
Army count on neutral cells (unclaimed castles/generals); 0 elsewhere.
Persistent visibility mask: 1 for any cell the agent has ever seen (max-pooled 3 × 3 owned-cell
halo).
Persistent mask: 1 for any cell where an enemy unit has ever been observed.
Persistent mask of all general positions ever revealed (own and opponent).
Persistent mask of all castle positions ever revealed.
Persistent mountain mask (visible mountains ∪ known padded border).
Current-frame mask of neutral-owned cells.
Current-frame mask of agent-owned cells.
Current-frame mask of opponent-owned cells.
Current-frame fog-of-war mask (cells not visible this step).
Mask of fog cells known to contain a structure (castle/mountain/general) or unseen padded border.
Absolute game step, broadcast as a constant map.
(timestep mod 50)/50, broadcast: phase within the army-production cycle.
Scalar: number of cells the agent owns, broadcast.
Scalar: total agent army, broadcast.
Scalar: number of cells the opponent owns, broadcast.
Scalar: total opponent army (last observed), broadcast.
Per-cell memory: most recently observed enemy army count at that cell (sticky, not reset when the
cell re-fogs).
Per-cell log-decayed age log(1 + ∆t)/5 where ∆t is the number of steps since the enemy was
last seen there (0 when currently visible).
Normalized column coordinate in [0, 1], broadcast across rows.
Normalized row coordinate in [0, 1], broadcast across columns.
Stack of Hhist per-cell differences own_army(t − k) − own_army(t − k − 1).
Stack of Hhist per-cell differences of enemy army counts.

TABLE S.II: Filtering ablation, every run: tournament Elo
of the final checkpoint after 24 hours and of the checkpoint
nearest to iteration 4,400 (equal frames), both from the roundrobin of Fig. 8, with the mean ± standard error over the five
seeds and the number of iterations completed in 24 hours.
48

Mean ± SE

Iter.

1934 2133 2114
1859 2007 1992
1876 1925 1935
1731 1749 1744

1991 ± 88
1956 ± 26
1898 ± 38
1748 ± 13

9448
6870
5401
4437

Iteration ≈ 4,400 (equal frames)
25%
1971
996
963 1937 1918
50%
1849 1885 1612 1944 1982
75%
1920 1660 1825 1823 1906
100%
1721 1796 1731 1749 1744

1557 ± 236
1855 ± 65
1827 ± 46
1748 ± 13

Fraction

44

45

Final checkpoint (24 h)
25%
2105 1669
50%
1954 1968
75%
1989 1763
100%
1721 1796

46

47

a) Definitions: One frame is one environment advanced
by one game turn with every player acting once; a batched call
that advances N environments counts as N frames. A step is
the full environment step: the game transition, the auto-reset
of finished games from a pre-generated pool of boards, and
the fog-of-war observations of every player. Both simulators
receive uniformly random actions (a random cell, direction,
and split, with a 10% chance of passing) so that the work per
frame is the same; maps are 24 × 24; games are truncated at
500 turns. The JAX benchmark keeps the observations of every
step in the state of its loop, so the compiler cannot remove
their computation, and the games continue across timed calls.

Compilation time is excluded by a warm-up call, and each
configuration is timed for at least 12 seconds. For the NumPy
simulator one worker process runs exactly one environment, so
“parallel environments” is the same axis for both simulators.
b) Hardware and software: Table S.IV lists the two
machines. The CPU node was allocated whole (all of its
memory and 64 hardware threads) so that no other job shared
it; on shared nodes the same measurements varied by 10–80%
between runs, which is why the CPU figures are medians of
three repetitions. The prior simulator is the NumPy/Numba
implementation of Straka and Schmid [17] at the commit used
for that paper’s own benchmark, driven through a vectorized
gymnasium wrapper with one process per environment.
TABLE S.IV: Machines used for the throughput measurements.
CPU node
GPU
JAX simulator
NumPy simulator

AMD EPYC 7543 (2 sockets × 32 cores × 2
threads), 64 threads allocated, whole node
one NVIDIA H200 NVL (141 GB), driver 575.51,
16 CPU threads allocated
released commit, JAX 0.11.1, Python 3.12
generals-bots at commit b1636da (April
2025), NumPy 2.2, Numba 0.61

c) Results: Table S.V contains every point of Fig. 4; all
GPU points come from one job. Table S.VI adds the team
and free-for-all modes at 65,536 environments, measured in
the same job as the two-player game. The NumPy simulator


## Page 14

14

TABLE S.III: Training hyperparameters.
Parameter

Value

Data
Parallel environments per device
Rollout length
Transitions per iteration
Kept by top-advantage filter
Game truncation
Seeds
Curriculum (BFS spawn distance)

512
512 turns
devices × 2 × 512 × 512 (both players)
25% by |Â| after global normalization; 131,072 per device
2,048 turns, reward 0
44 (final run, EMA and schedule runs); 44–48 (filter ablation); 44–47 (reward ablation)
2–6, 4–8, 6–13, 11–17, 17–28; advance at ≥ 60% wins vs. an opponent playing random moves

PPO
Minibatch size
Epochs per iteration
Clip range ϵ
Target KL
Value-loss coefficient β
Gradient-norm clip
Optimizer
Discount γ
GAE λ

1024 (so 128 optimizer steps per iteration)
1
0.2
0.02, checked after each epoch (never triggers with one epoch)
0.5
0.267
Adam, β1 = 0.9, β2 = 0.999, ϵ = 10−8 , no weight decay
1.0
0.9

Schedules (t = training iteration, s = optimizer step)

−6 , 1×10−4
Learning rate
clip 0.5 (s/512 + 1)−1.1 , 5×10

Entropy coefficient α
max 0.05 (t + 1)−0.2 , 10−3
Value head (HL-Gauss)
Bins
Range
σ

128
[−1, 1]
0.04

EMA decay τ

0.999, updated once per iteration over all parameters

runs one process per thread, up to the 64 allocated threads,
where its repetitions agree within 8%. Oversubscribing it gave
no reliable gain: with 256 processes on 64 threads the three
repetitions ranged from 5.7k to 10.4k frames per second.
TABLE S.VI: Game modes at 65,536 parallel environments
on one H200 (frames per second).
Mode
1v1
2v2
Four-player free-for-all

Frames per second
38.1M
18.6M
18.6M

S-VI. S IMULATOR C ORRECTNESS T ESTS
The released environment ships with a test suite of 145
unit and property tests (pytest, all passing at the released
commit). Table S.VII maps the rules of the game to the tests
that exercise them. Most tests are written against small handbuilt boards whose expected outcomes are computed by hand;
the mutual-capture tests additionally sweep 192 combinations
of defending army, attacking stack, split, and turn against an
independent Python oracle. Beyond the unit tests, the agent
of the main paper was trained exclusively in this simulator
and played more than a thousand rated games on the public
server through the same observation pipeline, which would
have exposed any discrepancy in the rules that matters for
play.
a) Agreement with recorded games: We validate the simulator against the version of G ENERALS . IO live on September
20, 2026: 10,000 ranked two-player games were replayed
through the simulator and compared with the game’s own

engine. A replay stores the starting board (mountains, castles
with their starting units, the two generals) and the ordered list
of moves, each with its player, source and destination cell, a
half-move flag, and the turn on which it was issued; games
that end by a resignation also carry that event. The games were
drawn at random from the ranked games played between the
start of the deployment window of Sec. VI and September
20, 2026 (the two-month window itself and 1,000 games of
the final day), all with at least 50 turns. Two event weekends
on which the ladder ran optional map features (lookouts and
tunnels, 396 games in the pool) are not part of the base game
and were excluded before sampling.
The reference is the game’s own engine: the JavaScript
the site ships to play replays back in the browser, which
implements the current rules, run offline on the same replay
files to record the board after every turn. A game replays
perfectly when three conditions hold: (i) after every turn from
the first to the last, the simulated board agrees with the
reference on the owner and the army count of every cell; (ii)
no recorded move is rejected by the simulator, that is, at the
start of its turn the mover owns the source cell with at least two
armies; and (iii) the game ends as recorded, by the recorded
capture on the recorded turn with the recorded winner, or, for
a game ended by a resignation, not before it. Condition (i) is
the strong one: a wrong production phase, combat rule, capture
rule, or resolution order shows up as a differing cell within a
few turns and then compounds.
All 10,000 games replay perfectly (Table S.VIII). The only
difference is the board after the final capture, where the game’s
engine still applies that turn’s army income to the winner while
the simulator stops at the capture; it affects no game. The same


## Page 15

15

TABLE S.V: Frames per second against the number of parallel environments. CPU rows are medians of three runs on one
whole node; the GPU row is a single run per point. A dash marks a configuration that was not measured: the NumPy simulator
runs one process per allocated thread, and the JAX CPU sweep stops once throughput saturates; 524,288 environments exceed
the GPU’s memory.
Parallel environments

1

16

32

64

256

1,024

4,096

16,384

65,536

131,072

262,144

NumPy, CPU node
JAX, same CPU node
JAX, one H200 GPU

1.1k
8.5k
16k

5.8k
48k
198k

7.7k
–
–

8.8k
84k
757k

–
155k
2.5M

–
411k
8.8M

–
474k
17.9M

–
548k
31.4M

–
684k
38.1M

–
–
40.8M

–
–
42.8M

TABLE S.VII: Rules of G ENERALS . IO and the tests that cover them.
Rule

Tests

Simultaneous moves and resolution
order
Combat arithmetic, ties, captures

test_move_order: contested neutral cell, head-on attacks, interception from a third cell

Move priority (the game’s current
rule)
Mutual capture in one turn
Army production and scoreboard
Fog of war and visibility
Map generation and spawn distance
Team play (2v2)
Free-for-all
Truncation and rewards
Optional rule modifiers

test_game_jax, test_mutual_capture (192-case oracle sweep; ties hold the cell),
test_rules_coverage (tied attacks on an enemy cell and on a neutral castle; half move
sends ⌊n/2⌋, all-in leaves one), test_multiplayer (capture requires a strictly larger force)
test_move_order: defensive moves first, attacks on a general last, larger army first, a chased
piece after its chaser
test_mutual_capture, test_deathtouch: reported as a draw under the competition rules
test_game_jax, test_build_castles, test_rules_coverage: generals and castles
every second turn, phase of the first increment, every owned plain cell on the 50-turn tick only,
land and army totals exact through capture and production
test_game_jax, test_rules_coverage (visible set is exactly the owned cells plus their
8-neighbourhood; structures_in_fog exact), test_multiplayer (team-shared sight)
test_spawn_distance,
test_grid_generation_performance,
test_rules_coverage: BFS distance floor, both generals present and connected, mountain
fraction within the requested band, castle counts
test_multiplayer: ally merge transfers ownership, team loses only when all its generals fall,
allies share the result, shared visibility
test_multiplayer: capture transfers all cells with armies halved, general becomes a castle,
victim eliminated and ignored, last player standing wins
test_rules_coverage, test_multiplayer: truncated flag exactly at the limit, zero
reward on truncation, auto-reset, ±1 by team result
test_build_castles, test_deathtouch

check on the other modes gives the same result: 1,000 ranked
free-for-all games (up to nine players) and 1,000 ranked 2v2
games, drawn uniformly from the month before September 21,
2026, all replay perfectly, with the game’s server-side events
(a player leaving, and the later hand-over of that player’s land)
applied as recorded. The replays, the scripts, the recorded
reference boards, and the per-game results are released under
paper/validation/; the whole check runs in about a
quarter of an hour on a laptop.

TABLE S.VIII: Replaying 10,000 ranked games, drawn from
the deployment window until September 20, 2026, through the
simulator, compared with the game’s own engine.
Games (random sample, current rules)
Recorded moves
Turns compared
Games whose board is identical to the game’s
engine after every turn
Recorded moves rejected by the simulator
Games ending by capture: recorded winner on the
recorded turn
Games ending by resignation: no earlier end

10,000
6,306,208
3,884,961
10,000
0
6,236 of 6,236
3,764 of 3,764

S-VII. A BLATION D ETAILS
a) Local Elo: Each local Elo figure comes from one
round-robin among the checkpoints it compares. Every pair
of checkpoints plays an equal number of games in each seat
on boards drawn from the full-game distribution (17–23 boards
with the generals at least 17 steps apart; the filter ablation of
Fig. 8 and the reward ablation of Fig. S.2 use the 18 × 18
boards they were trained on). A single Elo fit per figure,
initialized at 1500 for every checkpoint and optimized by 100
shuffled passes of stochastic updates with k = 0.01, places
them on one scale. Fig. S.2 has 256 games per pair among
104 checkpoints; Fig. 8 has 256 games per pair among 120
checkpoints (each run’s checkpoints at 4, 8, . . . , 20 hours, the
saved checkpoint nearest to the hour, and its final one); Fig. 9
(right) has 250 to 500 games per pair. Differences within one
figure are the meaningful quantity; values are not comparable
across figures. The EMA parameters are the ones evaluated
unless stated otherwise.
b) EMA versus last iterate: Fig. 7 uses direct games.
The three large-scale runs, each trained on four H200 GPUs
for 39,000 iterations, save the EMA (decay 0.999) and the
last-iterate parameters at the same iterations. At every 1,000
iterations from 1,000 to 39,000 of each run, the EMA checkpoint plays the last-iterate checkpoint of the same iteration,


## Page 16

16

2250
2000

Final agent (Sec. VI)
Schedule runs (Fig. 9)
Filter ablation (Fig. 8)
Reward ablation (Fig. S.2)

Runs Per run
1
3
20
8

4×H200, 7 days
4×H200, 7 days
1×H200, 24 h
1×H200, 48 h

GPU-h
672
2,016
480
382

Elo

Experiment

300

Shaped reward
Sparse reward

Shaping lead (Elo)

TABLE S.IX: Training compute per experiment. GPU-hours
are wall-clock hours times GPUs allocated.

1750
1500
1250

200
100
0
−100

250 games in each seat, on the full-game boards described
above, with one fixed key per iteration so that the three runs
play the same boards at the same iteration; 117 pairs
and

58,500 games in all. The lead is 400 log10 s/(1 − s) for the
EMA’s score s, with a draw counting half; the figure shows
its mean over the three runs and the range across them.
c) Evaluation during training: During training the current parameters play 512 games greedily against an opponent
that plays uniformly random moves, half in each seat; the win
rate drives the curriculum (Sec. V-C). The EMA and the lastiterate parameters are saved every 500 iterations.
d) Reward shaping: The eight runs of Sec. VII-C share
one configuration and differ only in the reward: the sparse ±1
at the end of the game, or the same reward plus Φ(s′ ) − Φ(s)
with γ = 1 and




′
log(l/l′ )
)
,
−1,
1
+
0.3
clip
,
−1,
1
,
Φ(s) = 0.3 clip log(a/a
log 1.6
log 1.3
where a, a′ and l, l′ are the two players’ army and land totals.
The terminal potential is zero, so the shaping term telescopes
to a constant of the start state and the optimal policy is
unchanged [28]. The shared configuration is a transformer with
embedding 384, depth 5, and feed-forward factor 3; 18 × 18
boards with the spawn-distance curriculum of Sec. V-C; 512
environments and 512 steps per iteration with every transition
kept; seeds 44 to 47 per reward; 24 hours on one H200 each,
about 5,000 iterations, then resumed from the iteration-5,000
checkpoint with its optimizer state and schedules for a second
24 hours, to about 10,000. The shaped runs add the potentialbased term on every curriculum stage. The EMA checkpoints
every 500 iterations to 5,000 and at 6,000, 8,000, and 10,000,
104 in total, play one round-robin with 256 games per pair on
18 × 18 boards with the generals 14–24 steps apart, truncated
at 1,024 turns, with the Elo fit described above.
Fig. S.2 shows the result. Shaping is behind on average for
the first 1,500 iterations and ahead in every seed pair from
2,500 to 6,000 iterations, by 149 Elo on average at 5,000
and 6,000; at 5,000 the shaped runs win 75% of direct games
against the sparse runs of the same iteration. By 10,000 the
mean lead is 93 Elo (65% of direct games), and it depends on
the seed: two pairs are level (+2 and −1 Elo) and two keep
a large lead (+152 and +219).
e) Compute: Table S.IX lists the training compute behind
every experiment. Training jobs ran on NVIDIA H200 NVL
GPUs.
S-VIII. L ADDER E VALUATION
This section documents the fixed-checkpoint match evaluation of Sec. VI from the platform’s own records. The game lists
of both accounts were retrieved from the public replay index of

5k

Iteration

10k

5k

10k

Iteration

Fig. S.2: Reward-shaping ablation. Left: local Elo of runs
trained with shaped reward (red) and sparse win/loss reward
(blue) over 10,000 iterations, four seeds each (thin) and their
mean (thick). Right: Elo lead of each shaped run over the
sparse run with the same seed at the same iteration: mean over
the four seed pairs (line) and the range across them (band).

G ENERALS . IO, which stores for every game its identifier, start
time, both players’ account names, and both players’ ratings at
that time. So that the record does not depend on the platform
keeping it, the release contains the replay file of each of the
1,147 rated games of the window together with this metadata,
a script that replays any of them in the simulator’s viewer,
and the per-game results of replaying them (all 1,136 games
with moves replay perfectly, Sec. S-VI); the official season
standings pages were also saved to the Internet Archive.
a) Accounts and window: The deployed checkpoint
is the EMA parameters of the final run (L_7d_gae90)
at iteration 38,000, the same on both accounts for
the whole window. It played under Average Joe and
L_7d_gae90_30k_ema (two accounts to gather games at
double rate). The first account had been used for earlier
development agents before the window; those games are not
part of the evaluation. The window is the two months from
2026-04-08, the first day of the second account, to 2026-0608 inclusive; it overlaps ten of the site’s standings weeks,
season 43 week 7 to season 44 week 6. It holds 1,147 rated 1v1
games against 173 accounts, 596 and 551 on the two accounts;
31 rated games between our two accounts and 67 unrated
custom games in the same period are excluded, except the 23game custom series against zero v3 in Table III of the main
paper; its one loss, replay C-sINIgzc, was a connection
failure on our side. No games were pre-arranged. The low
displayed ratings after gaps do not by themselves establish
an inactivity reset. The global replay record supports a season
reset on May 3; account-state and inactivity reconstruction are
examined separately in Sec. S-IX.
b) Opponents: Table S.X lists every opponent with at
least ten games in the window, with the accounts that the two
top players confirmed as theirs merged into one row. Human
and bot opponents are marked. The rating intervals of Table III
of the main paper count human opponents only.
c) Games against the top humans after the window: Table III of the main paper extends the records
against the two highest-rated humans to 2026-09-20; the
same checkpoint played the 15 rated games after the


## Page 17

17

Opponent

W

L

Peak

Mithraaaa
Kongbai
shimatetsu
hkjkgh
peacemaker 2 (bot)
satsukino
0dd
eVen
KyIe VaIentine
rubbish server
GSW NBA Champion
asdvlaksudhiouwenf
Hammer U
AtomicGamer2109
Syn28-19306
libai
Human.exe (bot)
zzd_bot release (bot)
Alexithymia
green321
Four side attack
GoldenKela
EklipZ
I Got Smoke

184
112
25
37
32
26
22
18
12
13
13
11
10
14
10
12
13
13
12
10
10
8
9
6

65
18
17
5
7
6
9
6
9
2
2
4
4
0
4
2
0
0
1
1
0
2
1
4

106
95
109
97
85
100
96
93
100
91
89
86
94
53
84
89
77
71
87
86
86
95
75
82

window. Against Mithraaaa, all as Sinyth (5–2):
2026-06-10 sQWsl1OMkH (W, second account); 2026-0610 D9XkFJB0g (W); 2026-06-22 -yPJRgASM (L, second account); 2026-09-15 y76mnthyF (W); 2026-09-20
ZXPTQxmsc (L); 2026-09-20 OAri6df-m (W); 202609-20 TAAKmA-Ix (W). Against shimatetsu, all as
Reisen (7–1): 2026-09-14 ABEnj8LS1 (W); 2026-09-14
mXUwqFPl3 (W); 2026-09-20 6xR4pJgSg (W); 2026-0920 EOBDgTspL (W); 2026-09-20 Ky95aMrVS (W); 202609-20 Lw8fdccwQ (L); 2026-09-20 1da_pARyu (W); 202609-20 BK95B_hxy (W). Games without a note were played
on Average Joe.
d) Win rate by opponent rating: Fig. S.3 plots the win
rate against human opponents by their rating at game time
with 95% Clopper–Pearson intervals; the values are those
of Table III of the main paper. A logistic regression of the
game outcome on the opponent’s rating, over the 1,069 games
against humans, gives a win probability of 0.68 against a 109rated opponent (95% bootstrap interval over games 0.62–0.74)
and places the opponent rating at which the agent would win
half of its games at 132 (120–151). Fitted on the 488 games
against opponents rated 90 or above only, the same quantity
is 123 with a wide interval (108–217). The platform does not
expose the uncertainty of its ratings, so we report the outcomes
directly.
e) Deployment and latency: The agent ran on a laptop
with an AMD Ryzen 5 PRO 6650U CPU and no GPU,
connected to the game server through the public bot API, and
issued one action per 0.5-second tick. Over 5,190 recorded
turns of 23 games, inference took 32 ms per turn (median),
37 ms at the 99th percentile, and at most 45 ms after the
first turn of a game. In a separate offline CPU check of

100

306-40

90

Win rate (%)

TABLE S.X: Opponents with at least ten rated games in the
window. Peak is the opponent’s highest rating at the time of
a game against the agent. shimatetsu includes Reisen;
Mithraaaa includes Sinyth and Perihelion.

198-37
263-67
110-48

80
70
60
50
40
<80

80-89

90-99

100+

Opponent rating at game time

Fig. S.3: Win rate against human opponents by their rating at
game time, with 95% Clopper–Pearson intervals; the dashed
line marks 50%.
the deployed checkpoint, peak resident memory stayed below
2 GiB, including model loading and runtime overhead. The
check used the same CPU model and ran 1,980 inference calls
over all 49 board shapes with each side from 17 to 23 cells,
with rendering and debug recording disabled.
S-IX. O FFICIAL W EEKLY S TANDINGS AND R ATING
R ECONSTRUCTION
This analysis complements the fixed-checkpoint match evaluation in Sec. S-VIII. It asks whether the deployed accounts’
first-place standing persists when all available ranked games
are replayed with common initial ratings and confirmed alternate accounts are combined. The reconstruction does not
recover the site’s hidden rating states; it is a separate rating of
the same games.
A. Ten Official Weekly Snapshots
We use the platform’s archived 1v1 standings for the ten
weeks that overlap the two-month deployment, season 43,
weeks 7–10, and season 44, weeks 1–6; the first and last
of these weeks are only partly inside the window.6 An agent
account is first in each of these ten consecutive end-of-week
snapshots (Table S.XI). We compare the accounts as the
website displayed them, without merging their official stars.
The snapshots are one longitudinal record.
B. Collection, Timing and Identity Resolution
We collect the public global replay index with overlapping
pages of at most 200 records, retain the raw JSON, and deduplicate by replay identifier. Two collections padded around the
window yield 359,721 records across game modes, including
202,585 ranked 1v1 records. All adjacent-page overlap checks
pass, and every game in the overlap with the 65 previously
cached account histories agrees in timestamp, participant
names, outcome and recorded stars.
We keep records with type 1v1 and ladder duel. The
API supplies game starts and turn counts, but not exact rating
update times. Games are sorted by estimated finish,
tfinish = tstart + 0.5 max(turns − 1, 0) s,

(3)

6 Official archives: https://generals.io/rankings/43 and https://generals.io/
rankings/44.


## Page 18

18

TABLE S.XI: Official weekly standings. A: Average Joe;
B: L_7d_gae90_30k_ema. The agent is rank 1 in every
row. Other is the highest account excluding our two accounts
and the three designated bots. Values are official stars.
Season/week Agent
43/7
43/8
43/9
43/10
44/1
44/2
44/3
44/4
44/5
44/6

B
B
A
A
A
B
B
B
B
A

Stars Other account
109.91
112.35
114.13
114.33
103.55
111.80
105.38
117.07
119.48
121.92

shimatetsu
shimatetsu
shimatetsu
Perihelion
Perihelion
Perihelion
Sinyth
zZz
I Got Smoke
d3st1ny

Stars

Gap

107.26
102.31
107.83
107.85
97.90
98.51
100.01
98.85
99.05
105.15

2.65
10.04
6.30
6.48
5.65
13.29
5.37
18.22
20.43
16.77

breaking ties by start time and replay identifier. The window
runs from 2026-04-08 00:00 UTC to 2026-06-08 23:59 UTC
by estimated finish. The site’s season reset on May 3 falls
inside it and does not affect the recomputation, which starts
every player from a common rating.
We resolve account renames with the API’s currentName
where available, avoiding conflation of reused historical
names. We then apply the confirmed ownership groups in
Table S.XII. Human account ownership is based on player
or author confirmation, not similarity of names or match
outcomes. Each group has one initial state and all its games
update that state. Pooling assumes one player behind the
merged accounts and can change both the mean and the
uncertainty; unknown alternate accounts remain separate.
The finish-time window contains 173,815 ranked records.
We exclude eight malformed records whose two positions
resolve to the same account and 31 games between our own
merged accounts. All other games remain, including short
games and games with no kills. The resulting dataset contains
173,776 games and 14,616 active merged identities.
Our conservative human comparison pool excludes the
agent and the three bot identities designated in the reconstruction protocol: Human.exe, bike9800 and zzd_bot
release. The remaining 14,613 identities may include further bots, so the pool is a superset of the human field. Participation filters below only restrict who can be the strongest
comparator; they never remove games or refit the ratings.
C. Chronological Elo and Day Bootstrap
Every identity starts at 1500. For a game between i and j,
the expected score and update are

−1
ei = 1 + 10(Rj −Ri )/400
,
(4)
Ri′ = Ri + K(yi − ei ),

Rj′ = Rj − K(yi − ei ),

(5)

where yi = 1 for a win and 0 for a loss. We make one
chronological pass at each of K = 10, 20, 40, without calendar
decay, and report all three. (The local Elo of the training
ablations, Sec. S-VII, is a different, repeated-pass fit.)
For a fixed comparison set H, the statistic of interest is
∆K = RA − max Rh ,
h∈H

(6)

where A is the merged agent. We partition games by their
UTC calendar day of estimated completion, giving D = 62
blocks. In each of 20,000 resamples (seed 2048), we sample
D day blocks with replacement. Every game in a selected
day receives that day’s common integer multiplicity. We sort
the resulting multiset by the original game order, so repeated
copies of a game are adjacent, and replay Elo from 1500.
This preserves chronological ordering while resampling whole
days of outcomes. We recompute the maximum over the entire
fixed set H in every draw, rather than comparing only with
the observed runner-up.
The fifth percentile of the resampled ∆K is the nominal
one-sided 95% lower bound for a positive lead; the 2.5th and
97.5th percentiles give a two-sided interval. The p-values of
Sec. VI-C are the fractions of resamples with ∆K ≤ 0. The
bounds quantify the variability of this Elo procedure under
day resampling; they do not cover dependence beyond a day,
model misspecification, or the retrospective choice of window
and analysis, and a player absent from a resample keeps the
initial rating.
With all 14,613 comparators (Table S.XIII), the lower
bounds are +66.4, −6.6 and −101.6 Elo at K =
10, 20, 40, respectively. At K = 10 the two-sided interval is
[+49.3, +227.8], so the lead is significant under both criteria;
at K = 20 it is [−32.9, +216.3], and the Monte Carlo interval
of the one-sided bound, about [−8.8, −4.3] Elo, shows that
its sign is not a resampling artifact. K sets the memory of
a rating, about 400/K games; K = 10 is the value FIDE
uses for established players rated 2,400 and above [26], and
among the ten highest-rated players the agent’s 1,147 games
are by far the most (the next has 403), whereas K = 40 is the
provisional-player setting that reflects only the last ten or so
games of every player.
At K = 20 the 571 players with at least 100 games give a
one-sided bound of +17.0 Elo (Table S.XIV), a two-sided
interval of [−7.4, +246.8], and a Monte Carlo interval of
[+14.7, +19.4] for the bound; adding at least five opponents
and five active days leaves 540 players and the same bound.
The ≥ 50-game group (1,055 players) behaves like the whole
field: the strongest competitor in a resample is often (43%
of resamples) a player with between 50 and 100 games and a
good stretch. The archive retains all tested participation scopes,
including unsuccessful ones. No activity threshold makes the
reported K = 40 one-sided bound positive.

D. OpenSkill Reconstruction and Model Uncertainty
We use the Plackett–Luce OpenSkill update with its default
uncertainty-reduction function [23], [29], initializing every
merged identity at µ0 = 50, σ0 = 50/3, with β = 50/6
and τ ∈ {0, 25/300, 50/300}. Before a game, the update
adds τ 2 to each participant’s variance. We set the numerical
floor to 10−4 and do not cap sigma or freeze its reduction on
rematches. The implementation agrees with openskill.js
version 4.1.1 to numerical precision. The agent is first by both
mean µ and conservative ordinal µ − 3σ under every setting.


## Page 19

19

TABLE S.XII: Confirmed identity groups applied before recomputing Elo and OpenSkill. Some listed aliases have no games
in the window; their inclusion does not add observations.
Identity

Accounts

Agent
shimatetsu
Mithraaaa
I Got Smoke

Average Joe, L_7d_gae90_30k_ema
shimatetsu, Reisen
Mithraaaa, Sinyth, Perihelion
szmD, I Got Smoke, O=O, Pi Day, safhubsabhkj, Love in a Puff

TABLE S.XIII: Elo recomputed over the two-month window.
The agent ranks first in all rows. Lead is relative to the
strongest identity in the conservative human comparison pool;
the final column is its one-sided 95% day-bootstrap lower
bound.
K

Agent Elo

Lead

Lower bound

10
20
40

2002.5
2127.5
2305.1

+154.4
+136.8
+155.6

+66.4
−6.6
−101.6

We export each player’s approximate Gaussian marginal interval µ ± 1.96σ. Under independent Gaussian skill marginals,
the pairwise comparison is
!
µA − µh
P (SA > Sh ) ≈ Φ p 2
.
(7)
σA + σh2
Here Φ and ϕ denote the standard normal cumulative distribution and density. To compare with the whole field, we integrate
Z ∞
Y  µA + σA z − µh 
P (SA > max Sh ) ≈
ϕ(z)
Φ
dz.
h∈H
σh
−∞
h∈H
(8)
We also report a conservative threshold union bound: for any
t,
"
#
X
P (SA > max Sh ) ≥ 1 − P (SA ≤ t) −
P (Sh ≥ t) .
h

h

+

(9)
We optimize t by a grid and local refinement. The bound
allows arbitrary dependence between players but assumes the
Gaussian marginals.
a) Inactivity sensitivity: The baseline leaves states unchanged between games. The official changelog describes
approximately one star per day of decay after 48 hours of
inactivity, with an adjustment for ladder availability, but does
not specify a sigma update [30]. We test the unverified rule
max(0, d − 2)
,
(10)
3
where d is wall-clock days since the last game. This reduces
µ − 3σ by one per additional inactive day. The adjustment is
applied before the next game and when evaluating an endpoint,
with no inflation before a player’s first game and no correction
for ladder closures. Any confirmed alias playing resets the
merged identity’s clock. We apply the rule throughout the
history, not only to final display values.
The rule was chosen on the season-44 record because it
lowers the RMSE against the recorded stars from 1.69 to 1.36,
µ− = µ,

σ− = σ +

with the fraction of later integer star values matched exactly
unchanged at 69%; it is not the server’s code, and the site’s
exact sigmas are not established.
The merged agent remains first under this sensitivity, while
joint probabilities change materially (Table S.XV). For the 571
comparators with at least 100 games, baseline probabilities of
97.7–99.3% become 65.4–72.2%. The much lower all-identity
probabilities reflect the large number of inactive players whose
uncertainty grows, not a reversal of the agent’s point rank. We
report both models rather than select the favorable one.
E. Reproducibility
The released archive holds the raw index pages, the deduplicated game export, the identity mapping, excluded records,
every player’s Elo and OpenSkill states, the bootstrap samples,
and the script that generates Fig. 6 and the tables of this section
from them.


## Page 20

20

TABLE S.XIV: Candidate-only participation sensitivity at K = 20. Every row uses the same complete game network and
bootstrap draws. These thresholds are retrospective, not independently specified confirmation populations.
Candidates

Count

One-sided 95% lower bound

Two-sided 95% interval

All comparison identities
≥ 20 games
≥ 50 games
≥ 100 games
≥ 100 games, 5 opponents, 5 days

14,613
2,229
1,055
571
540

−6.6
−6.6
−3.9
+17.0
+17.0

[−32.87, +216.29]
[−32.87, +216.29]
[−30.01, +219.23]
[−7.38, +246.82]
[−7.38, +246.85]

TABLE S.XV: Merged-player OpenSkill at the end of the window. Rank is by µ / µ − 3σ. Pall and P100 are joint probabilities
under independent Gaussian marginals for all 14,613 comparators and the 571 with at least 100 games; L100 is the Gaussian
marginal union lower bound. All values are conditional on the specified model.
Calendar rule
No calendar drift
No calendar drift
No calendar drift
Inactivity sensitivity
Inactivity sensitivity
Inactivity sensitivity

σA

Rank

0.00000 117.222 2.049
0.08333 119.979 2.589
0.16667 124.031 3.424
0.00000 127.565 3.539
0.08333 128.695 3.727
0.16667 130.915 4.156

τ

µA

1/1
1/1
1/1
1/1
1/1
1/1

Pall

P100

L100

16.22% 97.70% 85.49%
36.04% 98.85% 89.61%
61.90% 99.27% 91.71%
0.00% 65.41% 17.38%
0.00% 68.09% 22.46%
0.00% 72.16% 29.96%


