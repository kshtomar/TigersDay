## Page 1

Revisiting Regularized Policy Optimization for
Stable and Efficient Reinforcement Learning in Two-Player Games

Kazuki Ota 1 2 Takayuki Osa 2 Motoki Omura 1 Tatsuya Harada 1 2

arXiv:2602.10894v2 [cs.LG] 21 May 2026

Abstract

demand for computational resources often hinders reproducibility and practical application in resource-constrained
environments (Zhao et al., 2022).

Two-player games such as board games have long
been used as traditional benchmarks for reinforcement learning. This work revisits a policy optimization method with reverse Kullback-Leibler
regularization and entropy regularization and analyzes this combination in two-player zero-sum settings from theoretical and empirical perspectives.
From a theoretical perspective, we investigate the
stability of the policy update rule in two theoretical settings: game-theoretic normal-form games
and finite-length games. We provide novel convergence guarantees and verify our theoretical results through numerical experiments on synthetic
games. From an empirical perspective, we derive
a practical model-free reinforcement learning algorithm based on the regularized policy optimization. We validate the training efficiency of our
algorithm through comprehensive experiments on
five board games: Animal Shogi, Gardner Chess,
Go, Hex, and Othello. Experimental results show
that our agent learns more efficiently than existing
methods across environments.

To address this issue, recent studies have proposed modified search-based algorithms that reduce the depth and rollout count of the tree search during training (Hessel et al.,
2021; Danihelka et al., 2022). While these methods mitigate
the computational burden, they still fundamentally rely on
look-ahead search to construct improved policy targets. In
contrast, model-free RL methods, which are dominant in
robotics and continuous control due to their simplicity and
computational efficiency (Kroemer et al., 2021; Tang et al.,
2025), have not been fully explored in board games due to
perceived instability in multi-agent settings. This raises a
fundamental question: Can we design a pure model-free RL
algorithm that achieves stable and competitive learning with
significantly fewer training resources than search-based
counterparts?
We answer this question affirmatively by revisiting regularized policy optimization and analyzing it from both theoretical and empirical perspectives. Inspired by the insight that
AlphaZero implicitly solves a policy optimization problem
with KL regularization (Grill et al., 2020), we identify that
the instability of self-play RL in two-player games can be effectively tamed by a specific combination of regularization
techniques: reverse Kullback-Leibler (KL) regularization
for gradual policy updates and entropy regularization for sustained exploration. To theoretically validate the stability of
this approach, we derive novel convergence guarantees for
the resulting update rule in two theoretical settings: normalform games and finite-length games. We also verify these
theoretical results by numerical experiments.

1. Introduction
In the domain of two-player zero-sum games, search-based
reinforcement learning (RL) methods, exemplified by AlphaZero (Silver et al., 2018), have established themselves as
the state-of-the-art. While these approaches have achieved
superhuman performance by combining deep neural networks with look-ahead search including Monte-Carlo Tree
Search (MCTS), their success comes at a substantial computational cost. Indeed, it has been reported that the training
process of AlphaZero requires more than 10 GPU-years to
converge (Silver et al., 2018; Tian et al., 2019). This massive

Motivated by the theoretical insights, we investigate a practical model-free RL algorithm based on policy optimization
with reverse-KL regularization and entropy regularization,
which we refer to as KLENT. We validate the efficiency
of our agent through comprehensive experiments on five
board games: Animal Shogi, Gardner Chess, 9x9 Go, Hex,
and Othello. Without model-based search during training,
our agent achieved up to 4x higher training efficiency than
existing approaches. Our extensive ablation study verify the
importance of each techniques.

1

The University of Tokyo, Japan 2 RIKEN Center for Advanced Intelligence Project, Japan. Correspondence to: Kazuki
Ota <ota@mi.t.u-tokyo.ac.jp>.
Proceedings of the 43 rd International Conference on Machine
Learning, Seoul, South Korea. PMLR 306, 2026. Copyright 2026
by the author(s).

1


## Page 2

Revisiting Regularized Policy Optimization for Stable and Efficient Reinforcement Learning in Two-Player Games

The main contributions are summarized as follows:

Board games are highly complex decision-making tasks as
even human experts may spend minutes to hours deliberating on a single action. Due to this complexity, they have
served as a canonical benchmark for artificial intelligence
for several decades (Samuel, 1959; Tesauro et al., 1995;
Campbell et al., 2002; Silver et al., 2016; Yannakakis &
Togelius, 2018). Two-player zero-sum games, including
board games, can be formulated as an MDP. The reward is
assigned as RT = +1 for a win, RT = −1 for a loss, and
RT = 0 for a draw, while rewards at all other timesteps
t ∈ {0, 1, . . . , T − 1} are zero. By setting the discount
factor γ to 1, we ensure that the final outcome of the game
is directly reflected in the expected return.

1. We revisit a regularized policy optimization problem with reverse-KL regularization and entropy
regularization and derive policy update rule and
practical RL algorithm based on it.
2. From theoretical perspective, we provide novel convergence guarantees on two settings: normal-form
games and finite-length games and verify them with
numerical experiments.
3. From empirical perspective, we demonstrate that
our agent achieves more efficient learning than existing methods through comprehensive experiments
on board games.

3. Related Work
3.1. Regularized Policy Optimization

We would like to clarify that our main contributions do not
lie in proposing entirely new algorithmic ingredients. Instead, our contributions are new theoretical and empirical
characterizations of this specific regularized policy optimization in two-player games.

Several RL algorithms have been proposed based on the
paradigm of regularized policy optimization, which can
generally be formulated as follows:
maximize
EA∼π′ (·|s) [Qπ (s, A)] − R(π ′ ).
′

Although we focus on board games in this study, our assumption is merely an MDP with a finite action space. This class
of problems covers several real-world applications such as
discrete optimization, algorithmic discovery, and mathematical proving (Fawzi et al., 2022; Mankowitz et al., 2023;
Hubert et al., 2025), where search-based methods such as
AlphaZero are widely used. Our efficient algorithm may
also achieve efficient learning in these practical domains,
accelerating research on such real-world problems.

π

(1)

Here, π ′ is the optimized policy, π is the prior policy, and
R(π ′ ) is the regularization term. For example, if we define the regularization term as R(π ′ ) = −αH(π ′ ), where
H(π ′ ) is the entropy of the optimized policy π ′ , the optimal solution corresponds to a softmax policy π(a|s) ∝
exp(Qπ (s, a)/α). This policy has long been adopted in
prior studies, including classical approaches such as REINFORCE (Williams, 1992) and SARSA (Rummery & Niranjan, 1994; Van Seijen et al., 2009). Soft Q-Learning
(Haarnoja et al., 2017) and SAC (Haarnoja et al., 2018) are
methods that treat the entropy term as additional rewards.

2. Problem Setting
In this study, we formulate two-player zero-sum games such
as board games as reinforcement learning problems. Reinforcement learning (RL) (Sutton et al., 1998) is a framework
in which an agent learns a policy π through interactions
with an environment to maximize an expected return. This
framework can be formalized as a Markov Decision Process (MDP) (Bellman, 1957), consisting of a state space
S, an action space A, a transition probability function
P (s′ |s, a), a reward function r(s, a), and a discount factor γ ∈ [0, 1]. At each time step t, the agent selects an
action At ∈ A based on its policy π(At |St ) and the current
state St ∈ S. In response, the environment transitions to
the next state St+1 ∈ S according to the transition probability P (St+1 |St , At ) and provides a reward Rt = r(St , At ).
The objective of the agent
the expected
hP is to maximize
i
T
t
return E(St ,At ,Rt )∼(P,π)
t=0 γ Rt . Here, T represents
the terminal timestep
PTof an episode. The state-value function
V π (s) = E(P,π) [ t=0 γ t Rt |S0 = s] and the action-value
PT
function Qπ (s, a) = E(P,π) [ t=0 γ t Rt |S0 = s, A0 = a]
can be used to evaluate and improve the policy π.

Alternatively, if we define the regularization term as the
difference between prior policy π and optimized policy
π ′ , we can make the policy updates gradual. For example, TRPO (Schulman et al., 2015) and one variant of PPO
(Schulman et al., 2017) use the forward KL divergence
R(π ′ ) = βDKL (π∥π ′ ) and MPO (Abdolmaleki et al., 2018)
use the reverse KL divergence R(π ′ ) = βDKL (π ′ ∥π). Entropy regularization can also be combined to enhance exploration for these methods. Interestingly, Grill et al. (2020)
have pointed out that AlphaZero (Silver et al., 2018) is also
approximately solving a policy optimization problem with
KL regularization.
For the methods that leverage both reverse KL regularization
and entropy regularization, Vieillard et al. (2020a), Sokota
et al. (2022), and Zhan et al. (2023) provided the theoretical
properties of this combination. Following these lines of
research, we provide convergence guarantee on this combination of regularizations and validate it with numerical
experiments.
2


## Page 3

Revisiting
Regularized
Optimization for Stable and EfficientOur
Reinforcement
Learning
in Two-Player
Games
AlphaZero
AlphaZero
s Policy
Approach
s
Approach
Our
Approach
Approach
(KLENT)
(KLENT)
State State

State State

NeuralNeural
Network
Network +

NeuralNeural
Network
Network

+

PolicyPolicy
Action
Action
ValueValue
PolicyPolicy
StateState
ValueValue
(Vector)
(Vector)
(Vector)
(Vector) No Tree
(Vector)
(Vector)(Scalar)
(Scalar) with with
No Tree
Search
Search
Tree Tree
Search
Search
(a) Search-based agent

(b) Our agent

Figure 1. Conceptual comparison between search-based approaches and our agent KLENT. (a) Search-based methods such as AlphaZero
model the policy and the state-value function V (s), and use tree search to estimate the action-value function Q(s, a). (b) KLENT, by
contrast, directly models both the policy and the action-value function using neural networks, eliminating the need for search.
’

’

4. KL and Entropy Regularized Policy
Optimization

3.2. Self-Play RL in Two-Player Games
Search-based approaches have demonstrated strong performance in two-player games such as board games. One of
the most well-known algorithms is AlphaGo (Silver et al.,
2016). It combined supervised pre-training with human expert game records and fine-tuning by RL with MCTS, defeating a human world champion in the game of Go. AlphaGo
Zero (Silver et al., 2017) eliminated the need for supervised
pre-training, and AlphaZero (Silver et al., 2018) extended
it to general perfect-information finite-action games. Its
generality has enabled applications in other fields, including
mathematical and algorithmic discovery (Fawzi et al., 2022;
Mankowitz et al., 2023). Subsequent studies of AlphaZero
(Schrittwieser et al., 2020; Hubert et al., 2021; Ozair et al.,
2021; Schrittwieser et al., 2021) have extended its applicability to a wider range of RL settings, such as continuous
action spaces and partial observations.

In this study, we investigate KL and Entropy Regularized
Policy Optimization (KLENT). In Section 4.1, we describe
our policy update rule, detailing our policy optimization
problem and the solution to it. In Section 4.2, we explain
value function learning methodology, utilizing λ-returns
to stabilize the learning process. Section 4.3 presents the
practical RL algorithm with a pseudo code.
4.1. Policy Update Rule
In regularized policy optimization, it is well established
that reverse KL regularization yields gradual updates and
entropy regularization maintains exploration. In self-play,
optimizing a policy against constantly changing opponents
is a non-stationary problem requiring gradual updates to
prevent abrupt policy changes. Furthermore, addressing the
train-test distribution shift from unseen test-time opponents
requires moderate exploration to prevent over-fitting to the
policy of the agent itself. Reverse KL and entropy regularizations address non-stationarity and distribution shift,
respectively.

While these search-based approaches are powerful, their
computational demand has been noted as a limitation (Zhao
et al., 2022). To address this issue, Hessel et al. (2021) and
Danihelka et al. (2022) proposed methods that reduce tree
depth and rollout count, respectively. Our work shares the
goal of achieving efficient learning with these prior studies,
but takes a more drastic approach. While previous methods
reduce the amount of look-ahead search during training, we
aim to completely eliminate it. In this sense, our method can
be regarded as the zero-search limit of this line of research.
Conceptual comparison between search-based methods and
KLENT is illustrated in Figure 1.

Leveraging these two regularizers, we consider the following regularized policy optimization problem.
maximize
EA∼π′ (·|s) [Qπ (s, A)]
′
π

− βDKL (π ′ (·|s)∥π(·|s)) + αH(π ′ (·|s)).

(2)

Here, DKL (π ′ ∥π) is the reverse KL divergence between the
new policy π ′ and the current policy π, and H(π ′ ) is the
entropy of π ′ . The coefficients α and β are the non-negative
scalar hyperparameters which control the strength of the
regularization terms. Leveraging the fact that the action
space A of board games is finite, the optimal solution π ′
can be analytically derived in the following closed-form
expression:
 π

1
Q (s, a) + β log π(a|s)
π ′ (a|s) =
exp
, (3)
Z(s)
α+β

Another line of research aims to enhance game-playing
agents by incorporating game-specific knowledge. This approach has been adopted in both perfect-information games
(Romstad et al., 2016; Delorme, 2017; Wu et al., 2020)
and imperfect-information games (Moravčı́k et al., 2017; Li
et al., 2020; Perolat et al., 2022; Bakhtin et al., 2023), leading to strong performance. However, our aim is to design a
game-agnostic pure RL algorithm, which distinguishes our
work from these prior studies.
3


## Page 4

Revisiting Regularized Policy Optimization for Stable and Efficient Reinforcement Learning in Two-Player Games

where Z(s) =

P

a∈A exp



Qπ (s,a)+β log π(a|s)
α+β
′



4.3. Practical Algorithm

is a nor-

malization term to ensure that π (·|s) is a probability distribution. Appendix A provides the detailed derivation of
this optimal solution. In KLENT, this analytically obtained
policy π ′ is used for action selection during the training.

The practical algorithm of our agent KLENT is illustrated in
Algorithm 1. Starting from randomly initialized networks,
KLENT updates the policy πθ and the action-value function
Qθ alternating a self-play phase for data collection and a
fitting phase for network updates.

We model the policy as πθ (a|s) with a neural network.
When updating the parameter θ, the analytically obtained
optimal policy π ′ (·|s) is used as the learning target, and
fitting
P of θ is conducted to minimize the cross-entropy
− a∈A π ′ (a|s) log πθ (a|s).

In the self-play phase, the goal is to populate the on-policy
sample buffer D. During the episode, the actions are sampled from the policy π ′ using the current networks πθ and
Qθ . After the episode terminates, the λ-return Gλt is computed for all timesteps t. Samples are collected by repeatedly running episodes until the number of samples in the
buffer reaches a predefined capacity.

4.2. Learning Action-Value Function
In self-play methods for two-player games such as board
games, a common approach is to model the state-value function V π (s). One then runs MCTS and backs up state values
along future trajectories to estimate action values at the current state. These action-value estimates are used to update
the policy at the current state (Silver et al., 2018; Grill et al.,
2020; Danihelka et al., 2022). In contrast, KLENT directly
parameterize the action-value function Qπ (s, a) with a neural network and use it to compute Equation 3, as mentioned
in Figure 1. This enables model-free learning without relying on MCTS.

In the fitting phase, the data accumulated in the buffer D is
used to update the network parameter θ. The loss function
L(θ) is defined as follows:

 X

L(θ) = ED −
π ′ (a|S) log πθ (a|S) + (Qθ (S, A) − Gλ )2 .
a∈A

(4)
′

λ

Here, ED [·] indicates that (S, A, (π (a|S))a∈A , G ) are
sampled from the buffer D. This loss function is designed
to simultaneously optimize the policy and action-value networks, with the analytically obtained policy π ′ (·|S) and λreturn Gλ serving as targets for learning. By iterating these
self-play and fitting phases, the policy πθ and the actionvalue function Qθ are progressively refined and eventually
become strong.

In prior work (Silver et al., 2018; Grill et al., 2020; Danihelka et al., 2022), it is common to use the Monte Carlo
return as the learning target for the value function. However, in other areas of reinforcement learning, λ-returns are
also used since they can reduce variance (Sutton, 1988).
We conducted preliminary experiments on 9x9 Go using
a pretrained checkpoint (Koyamada et al., 2023), with results illustrated in Figure 2. We have confirmed that even
in a board game environment, an intermediate λ ∈ (0, 1)
minimizes the sum of squared bias and variance better than
λ = 1, which corresponds to the Monte Carlo return. Motivated by this observation, we use the λ-return Gλ as the
learning target for the value function in this work.

Algorithm 1 KLENT Algorithm
1: Initialize the policy network πθ (a|s).
2: Initialize the action-value network Qθ (s, a).
3: repeat
4:
D ← {}
5:
repeat
6:
Initialize the state S0 .
7:
for t = 0, . . . , T do

8:

π ′ (a|St ) ∝ exp

Qθ (St ,a)+β log πθ (a|St )
α+β





v̂t ← EA∼π′ (·|St ) Qθ (St , A)
Sample At ∼ π ′ (·|St ).
Execute At and observe (St+1 , Rt ).
end for
Compute λ-returns {Gλt }Tt=0 .

T
14:
D ← D ∪ (St , At , (π ′ (a|St ))a∈A , Gλt ) t=0
15:
until D reaches a predefined capacity.
16:
Update θ by minimizing L(θ) in (4).
17: until convergence.

9:
10:
11:
12:
13:

Figure 2. Results of preliminary experiments on bias-variance
tradeoff in 9x9 Go. Larger λ reduces squared bias but increases
variance, and an intermediate λ minimizes their sum.

4


## Page 5

Converge

(b)

∥R∥/2
1

(c)

← Our Guarantee
00
00

∥R∥/2
1

Boundary

∥R∥
2

(c)

1

00

(d)
11

Not Converge
0
0

1

2
1

12

1

(b)

1

00

(c)

0
0

1

13

1

0

2
1

Entropy
Entropyregularization
regularizationcoefficient
coefficientαα

Entropy Policy
regularization
coefficient α
of Player 1

Entropy Policy
regularization
coefficient α
of Player 1

(a) Theoretical results

(b) Experimental results

(c) Converging trajectory

0

Policy of Player 2

12

Count Up

by Sokota et al. (2022)

Policy of Player 2

← Guarantee Boundary

KL
regularization
coefficient β
Policy
of Player 2

∥R∥
2

KL
regularization
coefficient β
Policy
of Player 2

KL
KL regularization
regularization coefficient
coefficient ββ

Revisiting Regularized Policy Optimization for Stable and Efficient Reinforcement Learning in Two-Player Games

1

Policy of Player 1

(d) Oscillating trajectory

Policy

1

B

A
3

A
B

B

After 100
Episodes

6

A

A, B

5

WIN

B

After 2000
Theoretical
Results

5

6

0

1

2

State
3

4

5

6

Action
A
B

Action
A
B

Episodes

Action-Value Function
4

Action
A
B

4

State
3

Action
A
B

A

B

2

Action
A
B

A

2

Action
A
B

A

B

Action
A
B

0

After 0
Episodes

Action
A
B

Count Up Game
(7 states, 2 actions)

1

Figure 4. Experimental results on the finite-length game. Left: The transition diagram of the Count Up Game with 7 states and 2 actions.
Right: The evolution of the policy and action-value function and theoretically expected convergence limit.

5. Theoretical Analysis

This condition is illustrated in Figure 3a. For comparison,
the convergence condition derived in Sokota et al. (2022)
corresponds to αβ > ∥R∥22 . As shown in the figure, our
result covers a broader range of regularization coefficients
(α, β) than their result. The detailed statement and proof
are provided in Appendix C.1. Our proof strategy involves
analyzing the spectral radius of the Jacobian of the update
operator around the fixed point. We prove that the operator
norm is less than 1 under the condition above.

In this section, we investigate theoretical aspects of KLENT,
especially its convergence properties. Section 5.1 provides
a theoretical analysis of normal-form games, a standard
setting in game theory. Section 5.2 presents an analysis of
finite-length games, including sequential turn-based board
games. In both sections, we focus specifically on two-player
zero-sum games.

To verify this theoretical result, we conducted numerical experiments on the Matching
 Pennies game (Gibbons, 1992),
1 −1
defined by R = −1
1 , which has a spectral norm of
∥R∥2 = 2. We tried various combinations of α and β to
check convergence and the results are shown in Figure 3b.
By comparing the theoretical boundary in Figure 3a and
the experimental results in Figure 3b, we observe that the
boundary between convergence and divergence in the experiments matches our theoretical condition. It can also
be observed that the case (α, β) = (0, 0) results in nonconvergence, highlighting the necessity of regularization for
stable learning. Figures 3c and 3d further illustrate typical
policy trajectories, showing stable convergence inside the
boundary and limit cycles outside it.

5.1. Normal-Form Games
In this section, we investigate the convergence property of
our policy update rule in normal-form games. This setting is
standard in game-theoretic analysis and aligns with the theoretical setting used in prior work (Sokota et al., 2022). We
consider a two-player zero-sum game defined by a payoff
matrix R, where both players update their policies according to Equation 3. Under this setting, the following theorem
holds regarding the local linear convergence to the unique
fixed point.
Theorem 5.1. The policy update rule in Equation 3 is locally linearly convergent to the unique fixed point if the
following condition is satisfied:
α(α + 2β) > ∥R∥22 /4.

(5)
5

0

Policy of

Figure 3. Theoretical and experimental results on the normal-form game. (a) Theorem 5.1 guarantees convergence in red area. (b) The
yellow and purple areas indicate convergence and non-convergence in numerical experiments respectively. (c) With (α, β) = (0.5, 1),
which satisfies condition (5), the policies converge. (d) With (α, β) = (0.3, 1), which violates condition (5), the policies oscillate.

0

0


## Page 6

Revisiting Regularized Policy Optimization for Stable and Efficient Reinforcement Learning in Two-Player Games
Table 1. Five board game environments used for the experiments. Branching factor is the average number of legal actions over states
encountered in random rollouts generated by baseline agents in Pgx (Koyamada et al., 2023).
Game Name

Animal Shogi

Gardner Chess

9x9 Go

Hex

Othello

Observation Shape

(4, 3, 194)

(5, 5, 115)

(9, 9, 17)

(11, 11, 4)

(8, 8, 2)

Action Space Size

132

1225

82

122

65

Branching Factor

7.5

9.5

42.3

90.6

8.0

Initial State

5.2. Finite-Length Games
In this section, we discuss the convergence property of the
overall KLENT algorithm in sequential two-player zerosum games. Specifically, we assume that the game length is
finite. That is, there exists a positive integer Tmax such that
the terminal timestep T always satisfies T ≤ Tmax 1 . This
assumption can be justified for board games as games like
Hex and Othello naturally terminate when the board fills
up and others like Chess are typically truncated by rules to
ensure finiteness.
Under this assumption, we prove that the policy of the
KLENT agent converges to the entropy-regularized optimal policy, which satisfies the following equation:
π(a|s) =

1
exp(Qπ (s, a)/α).
Z(s)

(6)

Figure 5. Empirical results on learning efficiency. Average performance across five board games. Our agent (KLENT) achieves
up to 4x higher training efficiency than Gumbel AlphaZero, the
strongest competing baseline in our experiments.

As α → 0, this regularized equilibrium approaches a Nash
equilibrium of the original game (McKelvey & Palfrey,
1995). The detailed statement and proof are provided in
Appendix C.2. We prove this convergence via backward
induction from terminal states where fixed terminal values
propagate stability back to the root.

6. Experiments
In this section, we present our experimental results on board
games. Specifically, Section 6.1 provides the results of performance comparison on five board games, demonstrating
the efficiency of KLENT compared to existing methods.
Subsequently, we present the results of our ablation study
in Section 6.2, demonstrating the importance of the key
techniques in KLENT, namely KL regularization, entropy
regularization, and λ-returns. Lastly, we provide the experimental results on large-scale 19x19 Go in Section 6.3.

We empirically verified these theoretical results using a
Count Up Game as a synthetic testbed. As illustrated in the
left of Figure 4, this game consists of 7 states with 2 actions
each, where the player who reaches the WIN state wins the
game. We ran KLENT on this environment and presented
the evolution of learned policy and action-value function in
the right of Figure 4. After 2000 episodes, the learned policy
and action-value function align with the theoretical results,
confirming the consistency of our analysis. Furthermore, the
snapshot at 100 episodes reveals that the policy and values
near the terminal states are learned earlier than those near
the start, which is consistent with the backward propagation
mechanism described in our proof.

6.1. Performance Comparison
Setup. We employed five medium-scale board games
listed in Table 1 to compare the performance and the learning efficiency of KLENT and existing approaches. We
measured the win rates of each agent against anchored opponents with pretrained checkpoints from Koyamada et al.
(2023). For the horizontal axis, we employed the number

1

This assumption implies that the reachable state-transition
graph is acyclic, as the presence of a reachable directed cycle
would allow trajectories of unbounded length.

6


## Page 7

Revisiting Regularized Policy Optimization for Stable and Efficient Reinforcement Learning in Two-Player Games

22

Figure 6. Performance comparison between our agent KLENT and existing methods on five board games. KLENT achieves competitive
or higher efficiency compared to existing methods.

Figure 7. The results of the ablation study. They highlight the importance of all three techniques for consistently achieving high efficiency
across the environments.

of simulator evaluations which serves as an indicator of
the computational demand of training processes and has
been adopted in the literature, particularly when training
efficiency is of the primary interest (Wu et al., 2020). In
the evaluation, we have used a reactive policy for plotting
the learning curve in order to unify the test-time computational resources for all methods. As baselines for performance comparison, we used AlphaZero (Silver et al., 2018),
TRPO AlphaZero (Grill et al., 2020), and Gumbel AlphaZero (Danihelka et al., 2022) as search-based approaches,
and DQN (Mnih et al., 2015) and PPO (Schulman et al.,
2017) as model-free approaches. The network architecture
was unified across all experiments, specifically utilizing a
ResNet (He et al., 2016) with 6 residual blocks. The hyperparameters of KLENT were unified across all five environments and set to (α, β, λ) = (0.03, 0.1, e−1/8 ). Further
details of the experimental setup and implementation are
provided in Appendix E and Appendix F, respectively.

The detailed performances in each environment are also
presented in Figure 6. In Animal Shogi and Gardner Chess,
where search-based approaches demonstrate high performance with moderate number of simulator evaluations,
KLENT achieves competitive efficiency. In 9x9 Go, Hex,
and Othello, where search-based approaches require substantial training resources, KLENT demonstrates significantly higher efficiency. This pattern is reflected in the
branching-factor statistics in Table 1, where the branching
factor is measured as the mean number of legal actions. In
Animal Shogi and Gardner Chess, where the branching factors are 7.5 and 9.5, KLENT and search-based methods are
competitive. In contrast, in 9x9 Go and Hex, where the factors are 42.3 and 90.6, KLENT shows a clearer advantage.
This is consistent with the intuition that larger branching factors increase MCTS simulator-evaluation budgets, whereas
KLENT avoids look-ahead search.
We attribute the efficiency of KLENT to two design choices.
First, KLENT updates the policy analytically via regularization, rather than using MCTS outputs, which reduces
simulator evaluations and neural network inferences per
decision. Second, KLENT uses λ-returns as value targets
instead of the Monte Carlo returns commonly used in searchbased methods, improving target stability in value learning;
our ablation results support this effect. Together, analytical
policy updates and stable value targets appear to be the main
drivers of KLENT’s high learning efficiency.

Results. The average performances across the five environments are presented in Figure 5. The results show that
our agent KLENT achieves the most efficient learning on
average. In particular, the results indicate several-fold efficiency gains. For example, Gumbel AlphaZero required
300 million simulator evaluations to reach an average win
rate of 50%, whereas KLENT required only 75 million,
representing a fourfold efficiency gain.
7


## Page 8

Revisiting Regularized Policy Optimization for Stable and Efficient Reinforcement Learning in Two-Player Games

Figure 8. The evolution of KL Divergence
DKL (π ′ ∥π) in 9x9 Go. In KLENT, reverseKL regularization keeps it relatively low, resulting in gradual policy updates.

Figure 9. The evolution of policy entropy
H(π ′ ) in Animal Shogi. While KLENT
maintains the entropy, it becomes nearly
zero in KL Only.

We also evaluated AlphaZero, Gumbel AlphaZero and
KLENT in matches with test-time MCTS. For each method,
we used the checkpoint trained after 800 million simulator
evaluations. For KLENT, we adopted the Gumbel AlphaZero MCTS at test time. All agents including baseline
opponent used MCTS with 800 rollouts in matches. The
results in Table 2 show that KLENT attains high win rates
in average even when equipped with test-time MCTS.

five environments. We discuss the effect of each technique
below.
The effect of KL regularization can be observed by comparing the results of KLENT and ENT Only. In ENT Only,
KL regularization is removed so that the policy π ′ is repre1
sented as π ′ (a|s) = Z(s)
exp (Qθ (s, a)/α) . In other words,
the output of the policy network is completely ignored, and
actions are selected according to a softmax policy based
solely on the action-value function. According to the results, ENT Only exhibits degraded performance compared
to the original KLENT. Figure 8 shows the evolution of
the average KL divergence DKL (π ′ ∥π) in 9x9 Go, where
the performance gap between KLENT and ENT Only is
large. While KLENT keeps the divergence relatively low
via reverse-KL regularization, it is larger in ENT Only, suggesting more abrupt policy updates. These results suggest
that it is important to gradually update the policy.

Table 2. Win rates of each agent against the baseline agent in
matches using test-time MCTS. Each agent is trained with 800
million simulator evaluations. Average and standard error are
shown. “AZ” stands for AlphaZero.

AZ

Gumbel AZ

KLENT

Animal Shogi
Gardner Chess
9x9 Go
Hex
Othello

31±2%
64±3%
7±2%
8±5%
51±2%

67±5%
70±1%
37±2%
47±5%
47±3%

63±4%
81±1%
89±1%
98±1%
55±6%

Average

32.2%

53.6%

77.2%

Figure 10. The results of experiments in
19x19 Go. Even in the large-scale environment, KLENT achieves competitive learning
efficiency compared to AlphaZero.

The effect of entropy regularization can be analyzed by
comparing KLENT and KL Only. In KL Only, where the
entropy regularization is removed, performance degrades
significantly across all the five games. Specifically, in Animal Shogi, the win rate initially rises to 75% but subsequently declines, suggesting unstable learning. Figure 9
shows the evolution of the average entropy of the policy
π ′ in Animal Shogi. While KLENT maintains the entropy,
it rapidly decreases and becomes nearly zero in KL Only,
indicating that the policy becomes excessively deterministic.
These results suggest that encouraging sufficient exploration
is crucial for stable learning process.

6.2. Ablation Study
Setup. We conducted an ablation study to validate the
importance of the three key techniques in KLENT: KL regularization, entropy regularization, and the use of λ-returns.
We compared KLENT with the following four variants. KL
Only: Entropy regularization is removed by setting α = 0.
ENT Only: KL regularization is removed by setting β = 0.
1-Step KLENT: λ-returns are replaced with 1-step backups
by setting λ = 0. Monte Carlo KLENT: λ-returns are
replaced with Monte Carlo returns by setting λ = 1.

The effect of λ-returns can be observed by comparing
the results of KLENT, 1-Step KLENT, and Monte Carlo
KLENT. Replacing λ-returns with 1-step returns or Monte
Carlo returns results in a performance drop especially in
9x9 Go and Hex. As discussed in Section 4.2, the results
suggest the importance of balancing bias-variance trade-off
through the use of an intermediate λ.

Results. The results of our ablation study are shown in
Figure 7. The results demonstrate the importance of all three
techniques for consistently achieving high efficiency in the
8


## Page 9

Revisiting Regularized Policy Optimization for Stable and Efficient Reinforcement Learning in Two-Player Games

6.3. Large-Scale Game

Acknowledgements

Setup. We further conducted experiments in 19x19 Go,
comparing KLENT with AlphaZero. As Pgx (Koyamada
et al., 2023) does not provide the pretrained checkpoint
for 19x19 Go, we instead used the checkpoint released by
ElfOpen Go (Tian et al., 2019) for the anchored opponent.
For the network architecture, we used 20-block ResNet (He
et al., 2016) instead of 6-block one to capture features in
the larger board. KLENT used the same hyperparameters
(α, β, λ) = (0.03, 0.1, e−1/8 ).

We thank Yusuke Mukuta for fruitful discussions on the theoretical analysis. We thank Sotetsu Koyamada and Soichiro
Nishimori for their kind guidance on using the Pgx library.
This work was partially supported by JST Moonshot R&D
Grant Number JPMJPS2011, CREST Grant Number JPMJCR2015 and Basic Research Grant (Super AI) of Institute for AI and Beyond of the University of Tokyo. Kazuki
Ota was supported by JST SPRING, Grant Number JPMJSP2108. Takayuki Osa was supported by JSPS KAKENHI Grant Number JP25K03176.

Results. We present the results in Figure 10. We can observe that even in 19x19 Go, KLENT achieves competitive
learning compared to AlphaZero. Overall, our experimental
results demonstrate that the KLENT achieves high learning
efficiency in medium-scale environments, while also maintaining competitive learning in the large-scale environment.

Impact Statement
This paper presents work whose goal is to advance the field
of Machine Learning. There are many potential societal
consequences of our work, none of which we feel must be
specifically highlighted here.

7. Conclusions

References

In this study, we have revisited regularized policy optimization with reverse Kullback-Leibler regularization and entropy regularization and analyzed this combination on twoplayer zero-sum settings from theoretical and empirical perspectives. From theoretical perspective, we investigated the
stability of the policy update rule on two theoretical settings:
game-theoretic normal-form games and finite-length games.
From empirical perspective, we have also investigated practical RL algorithm KLENT with this combination. Our
experimental results have demonstrated learning efficiency
of KLENT compared to existing methods. Through our ablation study, we also validated the importance of these three
key techniques: KL regularization for gradual policy updates, entropy regularization for exploration, and λ-returns
for efficient and stable value function learning.

Abdolmaleki, A., Springenberg, J. T., Tassa, Y., Munos,
R., Heess, N., and Riedmiller, M. Maximum a posteriori policy optimisation. In International Conference on
Learning Representations, 2018.
Bakhtin, A., Wu, D. J., Lerer, A., Gray, J., Jacob, A. P.,
Farina, G., Miller, A. H., and Brown, N. Mastering
the game of no-press diplomacy via human-regularized
reinforcement learning and planning. In International
Conference on Learning Representations, 2023.
Balduzzi, D., Tuyls, K., Perolat, J., and Graepel, T. Reevaluating evaluation. In The Thirty-Second International
Conference on Neural Information Processing Systems,
2018.

A limitation of this study is that our empirical experiments
are focused to improve the efficiency. While we have shown
that KLENT can achieve efficient learning, this does not
necessarily mean that it achieves superior asymptotic performance when unlimited computational resources are given.
Although we consider our efficient approach to be valuable
for most practitioners and researchers in the community, our
results do not preclude the effectiveness of search-based
approaches including AlphaZero, particularly when massive
computational resources such as thousands of GPUs are
available.

Baudiš, P. and Gailly, J.-l. Pachi: State of the art open source
go program. Advances in computer games, pp. 24–38,
2011.
Baudiš, P. and Gailly, J.-l. Pachi: A fairly strong
go/baduk/weiqi playing program. https://github.
com/pasky/pachi, 2018. Retrieved September 1st,
2025.
Bellman, R. A markovian decision process. Journal of
mathematics and mechanics, pp. 679–684, 1957.

Our results have shown that even in board games, a domain
long dominated by search-based methods, properly revisiting existing regularization techniques can lead to stable and
efficient learning. We hope this encourages extending this
approach to other fields where specialized methods prevail,
further advancing reinforcement learning.

Bump, D., Farneback, G., and Bayer, A. Gnugo. http://
www.gnu.org/software/gnugo/gnugo.html,
2005. Retrieved September 1st, 2025.
Campbell, M., Hoane, A. J., and Hsu, F.-H. Deep blue. Artif.
Intell., 134:57–83, 2002.
9


## Page 10

Revisiting Regularized Policy Optimization for Stable and Efficient Reinforcement Learning in Two-Player Games

Chow, T. Y. What is a closed-form number? The American
Mathematical Monthly, 106(5):440–448, 1999. doi: 10.
1080/00029890.1999.12005066.

Hubert, T., Schrittwieser, J., Antonoglou, I., Barekatain,
M., Schmitt, S., and Silver, D. Learning and planning
in complex action spaces. In Meila, M. and Zhang, T.
(eds.), Proceedings of the 38th International Conference
on Machine Learning, volume 139 of Proceedings of
Machine Learning Research, pp. 4476–4486. PMLR, 18–
24 Jul 2021.

Christodoulou, P. Soft actor-critic for discrete action settings.
arXiv preprint arXiv:1910.07207, 2019. doi: 10.48550/
arXiv.1910.07207.
Danihelka, I., Guez, A., Schrittwieser, J., and Silver, D.
Policy improvement by planning with gumbel. In International Conference on Learning Representations, 2022.

Hubert, T., Mehta, R., Sartran, L., Horváth, M. Z., Žužić, G.,
Wieser, E., Huang, A., Schrittwieser, J., Schroecker, Y.,
Masoom, H., et al. Olympiad-level formal mathematical
reasoning with reinforcement learning. Nature, pp. 1–3,
2025.

Delorme, R. edax-reversi. https://github.com/
abulmo/edax-reversi, 2017. Version 4.4, Retrieved September 1st, 2025.

Kingma, D. P. and Ba, J. Adam: A method for stochastic
optimization. In 3rd International Conference on Learning Representations, ICLR 2015, San Diego, CA, USA,
May 7-9, 2015, Conference Track Proceedings, 2015.

Fawzi, A., Balog, M., Huang, A., Hubert, T., RomeraParedes, B., Barekatain, M., Novikov, A., Ruiz, F. J. R.,
Schrittwieser, J., Swirszcz, G., Silver, D., Hassabis, D.,
and Kohli, P. Discovering faster matrix multiplication algorithms with reinforcement learning. Nature, 610(7930):
47–53, 2022.

Koyamada, S., Okano, S., Nishimori, S., Murata, Y., Habara,
K., Kita, H., and Ishii, S. Pgx: Hardware-accelerated
parallel game simulators for reinforcement learning. In
Thirty-seventh Conference on Neural Information Processing Systems Datasets and Benchmarks Track, 2023.

Gibbons, R. Game Theory for Applied Economists. Princeton University Press, 1992.

Kroemer, O., Niekum, S., and Konidaris, G. A review of
robot learning for manipulation: challenges, representations, and algorithms. Journal of Machine Learning
Research, 22(1):30:1–30:82, 2021.

Grill, J.-B., Altché, F., Tang, Y., Hubert, T., Valko, M.,
Antonoglou, I., and Munos, R. Monte-carlo tree search
as regularized policy optimization. In International Conference on Machine Learning, pp. 3769–3778. PMLR,
2020.

Lanctot, M., Larson, K., Bachrach, Y., Marris, L., Li, Z.,
Bhoopchand, A., Anthony, T., Tanner, B., and Koop, A.
Evaluating agents using social choice theory, 2025.

Haarnoja, T., Tang, H., Abbeel, P., and Levine, S. Reinforcement learning with deep energy-based policies. In
International conference on machine learning, pp. 1352–
1361. PMLR, 2017.

Li, J., Koyamada, S., Ye, Q., Liu, G., Wang, C., Yang, R.,
Zhao, L., Qin, T., Liu, T.-Y., and Hon, H.-W. Suphx:
Mastering mahjong with deep reinforcement learning.
arXiv preprint arXiv:2003.13590, 2020.

Haarnoja, T., Zhou, A., Abbeel, P., and Levine, S. Soft
actor-critic: Off-policy maximum entropy deep reinforcement learning with a stochastic actor. In International
conference on machine learning, pp. 1861–1870. PMLR,
2018.

Liu, S., Gemp, I., Marris, L., Piliouras, G., Heess, N., and
Lanctot, M. Re-evaluating open-ended evaluation of
large language models. In The Thirteenth International
Conference on Learning Representations, 2025.

He, K., Zhang, X., Ren, S., and Sun, J. Identity mappings in
deep residual networks. In Computer Vision–ECCV 2016:
14th European Conference, Amsterdam, The Netherlands,
October 11–14, 2016, Proceedings, Part IV 14, pp. 630–
645. Springer, 2016.

Mankowitz, D. J., Michi, A., Zhernov, A., Gelmi, M., Selvi,
M., Paduraru, C., Leurent, E., Iqbal, S., Lespiau, J.-B.,
Ahern, A., Köppe, T., Millikin, K., Gaffney, S., Elster, S.,
Broshear, J., Gamble, C., Milan, K., Tung, R., Hwang, M.,
Cemgil, T., Barekatain, M., Li, Y., Mandhane, A., Hubert,
T., Schrittwieser, J., Hassabis, D., Kohli, P., Riedmiller,
M., Vinyals, O., and Silver, D. Faster sorting algorithms
discovered using deep reinforcement learning. Nature,
618(7964):257–263, 2023.

Hessel, M., Danihelka, I., Viola, F., Guez, A., Schmitt,
S., Sifre, L., Weber, T., Silver, D., and Van Hasselt, H.
Muesli: Combining improvements in policy optimization.
In Meila, M. and Zhang, T. (eds.), Proceedings of the 38th
International Conference on Machine Learning, volume
139 of Proceedings of Machine Learning Research, pp.
4214–4226. PMLR, 18–24 Jul 2021.

McKelvey, R. D. and Palfrey, T. R. Quantal response equilibria for normal form games. Games and economic
behavior, 10(1):6–38, 1995.
10


## Page 11

Revisiting Regularized Policy Optimization for Stable and Efficient Reinforcement Learning in Two-Player Games

Mnih, V., Kavukcuoglu, K., Silver, D., Rusu, A. A., Veness,
J., Bellemare, M. G., Graves, A., Riedmiller, M., Fidjeland, A. K., Ostrovski, G., et al. Human-level control
through deep reinforcement learning. nature, 518(7540):
529–533, 2015.

Schulman, J., Wolski, F., Dhariwal, P., Radford, A., and
Klimov, O. Proximal policy optimization algorithms.
arXiv preprint arXiv:1707.06347, 2017.
Shao, Z., Wang, P., Zhu, Q., Xu, R., Song, J., Bi, X., Zhang,
H., Zhang, M., Li, Y. K., Wu, Y., and Guo, D. Deepseekmath: Pushing the limits of mathematical reasoning in
open language models. arXiv preprint arXiv:2402.03300,
2024. doi: 10.48550/arXiv.2402.03300.

Moravčı́k, M., Schmid, M., Burch, N., Lisỳ, V., Morrill, D.,
Bard, N., Davis, T., Waugh, K., Johanson, M., and Bowling, M. Deepstack: Expert-level artificial intelligence in
heads-up no-limit poker. Science, 356(6337):508–513,
2017.

Silver, D., Huang, A., Maddison, C. J., Guez, A., Sifre, L.,
van den Driessche, G., Schrittwieser, J., Antonoglou, I.,
Panneershelvam, V., Lanctot, M., Dieleman, S., Grewe,
D., Nham, J., Kalchbrenner, N., Sutskever, I., Lillicrap, T.,
Leach, M., Kavukcuoglu, K., Graepel, T., and Hassabis,
D. Mastering the game of go with deep neural networks
and tree search. Nature, 529(7587):484–489, 2016.

Ozair, S., Li, Y., Razavi, A., Antonoglou, I., Van Den Oord,
A., and Vinyals, O. Vector quantized models for planning. In international conference on machine learning,
pp. 8302–8313. PMLR, 2021.
Perolat, J., De Vylder, B., Hennes, D., Tarassov, E., Strub, F.,
de Boer, V., Muller, P., Connor, J. T., Burch, N., Anthony,
T., et al. Mastering the game of stratego with model-free
multiagent reinforcement learning. Science, 378(6623):
990–996, 2022.

Silver, D., Schrittwieser, J., Simonyan, K., Antonoglou,
I., Huang, A., Guez, A., Hubert, T., baker, L., Lai, M.,
Bolton, A., Chen, Y., Lillicrap, T. P., Hui, F., Sifre, L.,
van den Driessche, G., Graepel, T., and Hassabis, D.
Mastering the game of go without human knowledge.
Nature, 550:354–359, 2017.

Raffin, A., Hill, A., Gleave, A., Kanervisto, A., Ernestus,
M., and Dormann, N. Stable-baselines3: Reliable reinforcement learning implementations. Journal of Machine
Learning Research, 22(268):1–8, 2021.

Silver, D., Hubert, T., Schrittwieser, J., Antonoglou, I., Lai,
M., Guez, A., Lanctot, M., Sifre, L., Kumaran, D., Graepel, T., Lillicrap, T., Simonyan, K., and Hassabis, D. A
general reinforcement learning algorithm that masters
chess, shogi, and go through self-play. Science, 362
(6419):1140–1144, 2018.

Romstad, T., Costalba, M., Kiiski, J., and et al. Stockfish.
https://stockfishchess.org, 2016. Version 7,
Retrieved September 1st, 2025.
Rummery, G. A. and Niranjan, M. On-line Q-learning
using connectionist systems, volume 37. University of
Cambridge, Department of Engineering Cambridge, UK,
1994.

Sokota, S., D’Orazio, R., Kolter, J. Z., Loizou, N., Lanctot,
M., Mitliagkas, I., Brown, N., and Kroer, C. A unified approach to reinforcement learning, quantal response
equilibria, and two-player zero-sum games. In Deep Reinforcement Learning Workshop NeurIPS 2022, 2022.

Samuel, A. L. Some studies in machine learning using
the game of checkers. IBM Journal of research and
development, 3(3):210–229, 1959.

Song, H. F., Abdolmaleki, A., Springenberg, J. T., Clark,
A., Soyer, H., Rae, J. W., Noury, S., Ahuja, A., Liu,
S., Tirumala, D., Heess, N., Belov, D., Riedmiller, M.,
and Botvinick, M. M. V-mpo: On-policy maximum a
posteriori policy optimization for discrete and continuous control. In International Conference on Learning
Representations, 2020.

Schrittwieser, J., Antonoglou, I., Hubert, T., Simonyan, K.,
Sifre, L., Schmitt, S., Guez, A., Lockhart, E., Hassabis,
D., Graepel, T., Lillicrap, T., and Silver, D. Mastering
atari, go, chess and shogi by planning with a learned
model. Nature, 588(7839):604–609, Dec 2020.
Schrittwieser, J., Hubert, T., Mandhane, A., Barekatain,
M., Antonoglou, I., and Silver, D. Online and offline
reinforcement learning by planning with a learned model.
Advances in Neural Information Processing Systems, 34:
27580–27591, 2021.

Sutton, R. S. Learning to predict by the methods of temporal
differences. Machine Learning, 3(1):9–44, Aug 1988.
Sutton, R. S., Barto, A. G., et al. Reinforcement learning:
An introduction, volume 1. MIT press Cambridge, 1998.

Schulman, J., Levine, S., Abbeel, P., Jordan, M., and Moritz,
P. Trust region policy optimization. In Bach, F. and Blei,
D. (eds.), Proceedings of the 32nd International Conference on Machine Learning, volume 37 of Proceedings
of Machine Learning Research, pp. 1889–1897, Lille,
France, 07–09 Jul 2015. PMLR.

Tang, C., Abbatematteo, B., Hu, J., Chandra, R., Martı́nMartı́n, R., and Stone, P. Deep reinforcement learning for
robotics: A survey of real-world successes. In Proceedings of the AAAI Conference on Artificial Intelligence,
volume 39, pp. 28694–28698, 2025.
11


## Page 12

Revisiting Regularized Policy Optimization for Stable and Efficient Reinforcement Learning in Two-Player Games

Tesauro, G. et al. Temporal difference learning and tdgammon. Communications of the ACM, 38(3):58–68,
1995.
Tian, Y., Ma, J., Gong, Q., Sengupta, S., Chen, Z., Pinkerton, J., and Zitnick, L. ELF OpenGo: an analysis
and open reimplementation of AlphaZero. In Chaudhuri, K. and Salakhutdinov, R. (eds.), Proceedings of
the 36th International Conference on Machine Learning, volume 97 of Proceedings of Machine Learning
Research, pp. 6244–6253. PMLR, 09–15 Jun 2019.
URL https://proceedings.mlr.press/v97/
tian19a.html.
Van Seijen, H., Van Hasselt, H., Whiteson, S., and Wiering,
M. A theoretical and empirical analysis of expected
sarsa. In 2009 ieee symposium on adaptive dynamic
programming and reinforcement learning, pp. 177–184.
IEEE, 2009.
Vieillard, N., Kozuno, T., Scherrer, B., Pietquin, O., Munos,
R., and Geist, M. Leverage the average: an analysis of kl
regularization in reinforcement learning. In Larochelle,
H., Ranzato, M., Hadsell, R., Balcan, M., and Lin, H.
(eds.), Advances in Neural Information Processing Systems, volume 33, pp. 12163–12174. Curran Associates,
Inc., 2020a.
Vieillard, N., Pietquin, O., and Geist, M. Munchausen reinforcement learning. In Advances in Neural Information
Processing Systems, 2020b.
Williams, R. J. Simple statistical gradient-following algorithms for connectionist reinforcement learning. Machine
learning, 8:229–256, 1992.
Wu, T.-R., Wei, T.-H., and Wu, I.-C. Accelerating and improving alphazero using population based training. In
Proceedings of the AAAI Conference on Artificial Intelligence, volume 34, pp. 1046–1053, 2020.
Yannakakis, G. N. and Togelius, J. Artificial intelligence
and games, volume 2. Springer, 2018.
Zhan, W., Cen, S., Huang, B., Chen, Y., Lee, J. D., and Chi,
Y. Policy mirror descent for regularized reinforcement
learning: A generalized framework with linear convergence. SIAM Journal on Optimization, 33(2):1061–1091,
2023. doi: 10.1137/21M1456789.
Zhao, D., Tu, S., and Xu, L. Efficient learning for AlphaZero via path consistency. In Chaudhuri, K., Jegelka,
S., Song, L., Szepesvari, C., Niu, G., and Sabato, S. (eds.),
Proceedings of the 39th International Conference on Machine Learning, volume 162 of Proceedings of Machine
Learning Research, pp. 26971–26981. PMLR, 2022.

12


## Page 13

Revisiting Regularized Policy Optimization for Stable and Efficient Reinforcement Learning in Two-Player Games

Appendix
Table of Contents
• Part I: Derivation of the Proposed Method
– Appendix A: Derivation of the Analytical Solution for the Regularized Policy Optimization Problem . . . . . . . 13
– Appendix B: Details of Preliminary Experiments on Bias-Variance Trade-Off . . . . . . . . . . . . . . . . . . . . . . . . . . . . 15
• Part II: Details of Theoretical Analysis
– Appendix C: Details of Theoretical Analysis . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 15
* Appendix C.1: Normal-Form Games . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 15
* Appendix C.2: Finite-Length Games . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 20
– Appendix D: Details on Count Up Game . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 20
• Part III: Details of Experiments
– Appendix E: Experimental Setup Details . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 22
– Appendix F: Implementation Details . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 22
– Appendix G: Sensitivity Analysis of Hyperparameters in KLENT . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 23
– Appendix H: Experimental Comparison of Network Architectures . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 24
– Appendix I: Experimental Comparison with Other Regularized Policy Optimization Approaches . . . . . . . . . . . 24
– Appendix J: Experimental Comparison with Recent Model-Free Approaches . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 25
– Appendix K: Additional Evaluation on the Reliability of the AlphaZero Implementation . . . . . . . . . . . . . . . . . . . 25
* Appendix K.1: Reliability of the Pgx Implementation as a Baseline . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 25
* Appendix K.2: Performance Comparison with Other Implementations . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 25
– Appendix L: Extended Experiments on Rollout Counts and Training Budgets for AlphaZero . . . . . . . . . . . . . . . 26
* Appendix L.1: Performance of AlphaZero with Varying Rollout Counts in 9x9 Go . . . . . . . . . . . . . . . . . . . . 26
* Appendix L.2: Performance of AlphaZero with Varying Rollout Counts in 19x19 Go . . . . . . . . . . . . . . . . . . 26
* Appendix L.3: Performance of AlphaZero with Increased Training Budgets . . . . . . . . . . . . . . . . . . . . . . . . . . . 27
– Appendix M: Strength Scaling with Additional Test-time Computation . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 28
– Appendix N: Head-to-Head Matches . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 29
* Appendix N.1: Evaluation against Pachi and GnuGo in 9x9 Go . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 29
* Appendix N.2: Head-to-Head Match against AlphaZero in 19x19 Go . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 29
– Appendix O: Performance Comparison in Elo Ratings . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 30
– Appendix P: Computational Requirements . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 30
• Part IV: Further Discussions
– Appendix Q: Extension to Stochastic Environments . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 31
– Appendix R: Extension to Continuous Action Spaces . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 31

Part I: Derivation of the Proposed Method
A. Derivation of the Analytical Solution for the Regularized Policy Optimization Problem
Here, we provide the formal mathematical definitions of the terms in Definition A.1 and present the proof for the derivation
of the optimal solution in Equation 3 in Theorem A.2. For simplicity, we do not explicitly write the considered state s in the
following equations.
13


## Page 14

Revisiting Regularized Policy Optimization for Stable and Efficient Reinforcement Learning in Two-Player Games

Definition A.1 (KL divergence and entropy). Let A be a finite set and ∆ be the set of all probability mass functions over A.
The Kullback-Leibler (KL) divergence between two probability mass functions π ′ ∈ ∆ and π ∈ ∆ over a finite set A is
defined as:
X
π ′ (a)
DKL (π ′ ∥π) =
π ′ (a) log
,
(7)
π(a)
a∈A

′
(a)
π (a) log ππ(a)
= 0 and π(a) > 0 for all a ∈ A. The entropy of a probability

′

where it is assumed that π (a) = 0 =⇒
mass function π ′ ∈ ∆ over A is defined as:

′

H(π ′ ) = −

X

π ′ (a) log π ′ (a),

(8)

a∈A

where it is assumed that π ′ (a) = 0 =⇒ π ′ (a) log π ′ (a) = 0.
Theorem A.2 (Formal Derivation of the Analytical Solution π ′ ). Let A be a finite set, π(a) a probability mass function over
A, Q(a) : A → R a function, and ∆ the set of all probability mass functions over A. Consider the following optimization
problem:
maximize
EA∼π′ [Q(A)] − βDKL (π ′ ∥π) + αH(π ′ ),
(9)
′
π ∈∆

where β > 0 and α > 0. Then, the optimal solution is given by:


1
Q(a) + β log π(a)
π ′ (a) = exp
,
Z
α+β
where
Z=

X
a∈A


exp

Q(a) + β log π(a)
α+β

(10)


(11)

is the normalization constant.
Proof. Define the Lagrangian as follows:
!
′

L(π , λ) =

X

′

′

′

π (a)Q(a) − βDKL (π ∥π) + αH(π ) − λ

a∈A

X

′

π (a) − 1 ,

(12)

a∈A

where λ is the Lagrange multiplier enforcing the constraint that π ′ (a) is a probability mass function.
Using the method of Lagrange multipliers, we find π ′ that satisfies
∇π′ L(π ′ , λ) = 0.

(13)

Expanding this condition yields:

⇐⇒

∇π′ L(π ′ , λ) = 0
X
∇π ′
π ′ (a)Q(a) − βDKL (π ′ ∥π) + αH(π ′ ) − λ
a∈A

⇐⇒
⇐⇒

(14)
!!
X

π ′ (a) − 1

=0

(15)

a∈A

Q(a) + β log π(a) − (β + α) (log π ′ (a) + 1) − λ = 0,
Q(a) + β log π(a)
log π ′ (a) =
+ (const.), ∀a ∈ A.
β+α

∀a ∈ A

(16)
(17)

Since π ′ (a) must be a probability mass function, the solution is given by Equation 10.
Remark A.3. Here, the Lagrange multiplier λ is unrelated to the λ in λ-returns.
Remark A.4. The advantage of combining reverse KL and entropy regularization is that it yields an explicit, closed-form
analytical update. For example, forward KL regularization alone admits an analytical solution (Grill et al., 2020), but it
lacks explicit exploration. Conversely, combining forward KL and entropy leads to an optimality equation involving the
Lambert W function, and does not yield an elementary closed-form update without special functions (Chow, 1999). In
contrast, combining reverse KL and entropy provides a directly computable analytical solution, as shown in Theorem A.2.
14


## Page 15

Revisiting Regularized Policy Optimization for Stable and Efficient Reinforcement Learning in Two-Player Games

B. Details of Preliminary Experiments on Bias-Variance Trade-Off
In Figure 2, we have demonstrated the bias-variance trade-off of λ-returns in 9x9 Go environment. For the detailed
experimental setup, we fixed both the policy and the value function using a pretrained baseline model from Pgx library
(Koyamada et al., 2023) in order to isolate the effect of varying λ. Since estimating the bias requires access to the true action
value, which is not directly observable, we approximated the ground-truth value by computing the Monte Carlo return 1,000
times from the same state action pair and taking the average as a surrogate for the true value.

Part II: Details of Theoretical Analysis
C. Details of Theoretical Analysis
C.1. Normal-Form Games
In this subsection, we analyze the local linear convergence of the regularized policy update map that arises in two-player
zero-sum normal-form games.
Definition C.1 (Simplex and its interior). For a positive integer m, define
∆ := {p ∈ Rm | ∀i, pi ≥ 0, ⟨p, 1⟩ = 1} ,

int∆ := {p ∈ ∆ | ∀i, pi > 0} ,

where 1 = (1, . . . , 1)⊤ ∈ Rm .
Definition C.2 (Component-wise logarithm). For p ∈ int∆, define
log p := (log p1 , . . . , log pm )⊤ ∈ Rm .
Definition C.3 (Entropy). Define H : int∆ → R by
H(p) := −p⊤ log p = −

m
X

pi log pi .

i=1

When needed, we also use its continuous extension to ∆:
H(p) := −

m
X

pi log pi ,

0 log 0 := 0.

i=1

Definition C.4 (Softmax). Define σ : Rm → int∆ by
⊤

m

∀z = (z1 , . . . , zm ) ∈ R ,

σ(z) :=

ez1
Pm

j=1 e

!⊤

ez m

zj

, . . . , Pm

j=1 e

zj

.

Softmax is invariant to constant shifts: for any κ ∈ R,
σ(z + κ1) = σ(z).
Lemma C.5 (Jacobian of softmax). For any x ∈ Rm ,
∇σ(x) = diag(σ(x)) − σ(x)σ(x)⊤ .
Moreover, if p = σ(x) ∈ int∆, then diag(p) − pp⊤ is positive semidefinite with Ker(diag(p) − pp⊤ ) = span{1}, and
hence it is positive definite on 1⊥ := {v ∈ Rm | ⟨v, 1⟩ = 0}.
Lemma C.6 (Operator-norm bound of the softmax Jacobian). For any p ∈ ∆,
diag(p) − pp⊤ 2 ≤
Consequently, for any z ∈ Rm ,
∥∇σ(z)∥2 ≤
15

1
.
2

1
.
2


## Page 16

Revisiting Regularized Policy Optimization for Stable and Efficient Reinforcement Learning in Two-Player Games

Proof. Let v ∈ Rm be any unit vector. Then
v ⊤ (diag(p) − pp⊤ )v =

m
X

pi vi2 −

m
X

i=1

pi v i

2

i=1

equals the variance Var(X) of a random variable X with P(X = vi ) = pi . By Popoviciu’s inequality,
(max X − min X)2
.
4
√
√
Since maxi vi − minj vj ≤ maxi,j |vi − vj | ≤ maxi,j ∥ei − ej ∥2 ∥v∥2 = 2, we obtain Var(X) ≤ ( 2)2 /4 = 1/2.
Taking the supremum over unit vectors v yields ∥diag(p) − pp⊤ ∥2 ≤ 1/2. The second claim follows from Lemma C.5 with
p = σ(z).
Var(X) ≤

Lemma C.7 (Local linear convergence from Jacobian contraction). Let (Rn , ∥ · ∥) be a normed space and let F : Rn → Rn
be C 1 . Assume x∗ ∈ Rn satisfies F (x∗ ) = x∗ and ∥∇F (x∗ )∥op < 1. Then there exist ε > 0 and q ∈ (0, 1) such that for
all x with ∥x − x∗ ∥ < ε and all k ≥ 0,
∥F k (x) − x∗ ∥ ≤ q k ∥x − x∗ ∥.
In other words, F k (x) converges to x∗ locally linearly.
Proof. By continuity of ∇F , there exist ε > 0 and q ∈ (0, 1) such that ∥∇F (x)∥op ≤ q for all x in B := {x | ∥x−x∗ ∥ < ε}.
For any x, y ∈ B, define γ(t) = tx + (1 − t)y. By the fundamental theorem of calculus,
Z 1
F (x) − F (y) =

∇F (γ(t))(x − y) dt,
0

R1
hence ∥F (x) − F (y)∥ ≤ 0 ∥∇F (γ(t))∥op dt · ∥x − y∥ ≤ q∥x − y∥. Thus F is a contraction on B. Taking y = x∗ and
using F (x∗ ) = x∗ , we obtain
∥F (x) − x∗ ∥ ≤ q∥x − x∗ ∥
(x ∈ B).
Hence F (B) ⊂ B. By induction, for all k ≥ 0 and x ∈ B,
∥F k (x) − x∗ ∥ ≤ q k ∥x − x∗ ∥.
This inequality gives local linear convergence. In particular, since q ∈ (0, 1), we have q k → 0, and therefore
limk→∞ F k (x) = x∗ .
Theorem C.8 (Local linear convergence of the regularized dynamics). Let α, β ∈ R>0 and let A ∈ Rm×m . Define
f : (int∆)2 → (int∆)2 by
 
 
 
log p
σ Aq+β
p
α+β
f
=   −A⊤ p+β log q  .
q
σ
α+β
Let (p∗ , q ∗ ) ∈ (int∆)2 be a fixed point of f . Define
P ∗ := diag(p∗ ) − p∗ p∗ ⊤ ,

Q∗ := diag(q ∗ ) − q ∗ q ∗ ⊤ .

If
α(α + 2β) > ∥P ∗1/2 AQ∗1/2 ∥22 ,

(18)

then f is locally linearly convergent around (p∗ , q ∗ ), which implies that there exists a neighborhood U of (p∗ , q ∗ ) such that
for all (p0 , q0 ) ∈ U , the iterates (pk+1 , qk+1 ) = f (pk , qk ) satisfy
lim (pk , qk ) = (p∗ , q ∗ ).

k→∞

16


## Page 17

Revisiting Regularized Policy Optimization for Stable and Efficient Reinforcement Learning in Two-Player Games

Proof. Step 1: Coordinate transform. Let
Π := I −

1 ⊤
11
m

be the orthogonal projection onto 1⊥ . By Definition C.4, softmax is shift-invariant, hence for any z ∈ Rm ,
σ(z) = σ(Πz).
Define F : 1⊥ × 1⊥ → 1⊥ × 1⊥ by
Π Aσ(y)+βx
α+β

 
x
F
:=
y

!

⊤

σ(x)+βy
Π −A α+β

1
=
α+β


Π
0



Aσ(y) + βx
0
.
Π
−A⊤ σ(x) + βy

Using σ(·) = σ(Π·), we can write
f=
where

 
 
σ
log
◦F ◦
,
σ
log

 
log
(p, q) = (log p, log q). Therefore, local convergence of F around the fixed point
log
(x∗ , y ∗ ) := (Π log p∗ , Π log q ∗ )

implies local convergence of f around (p∗ , q ∗ ) by continuity of log and σ.
Step 2: Jacobian of F at the fixed point. Let P ∗ = ∇σ(x∗ ) and Q∗ = ∇σ(y ∗ ). By Lemma C.5, these coincide with
P ∗ = diag(p∗ ) − p∗ p∗ ⊤ and Q∗ = diag(q ∗ ) − q ∗ q ∗ ⊤ . Differentiating F yields



1
βI
AQ∗
Π 0
∇F (x∗ , y ∗ ) =
.
−A⊤ P ∗ βI
α+β 0 Π
Since the domain is 1⊥ × 1⊥ , Π acts as the identity and can be omitted when evaluating operator norms restricted to this
subspace.
Step 3: A weighted norm and the operator-norm bound. Define a norm ∥ · ∥∗ : 1⊥ × 1⊥ → R≥0 by
 
p
x
:= x⊤ P ∗ x + y ⊤ Q∗ y.
y ∗
By Lemma C.5, P ∗ and Q∗ are symmetric
positive definite on 1⊥ , so ∥ · ∥∗ is a valid norm on 1⊥ × 1⊥ . Let S :=
 
x
diag(P ∗1/2 , Q∗1/2 ). Then for z =
,
y
∥z∥∗ = ∥Sz∥2 .
Hence for any linear map L on 1⊥ × 1⊥ ,
∥L∥∗,op = ∥SLS −1 ∥2 .
Applying this to L = ∇F (x∗ , y ∗ ) gives
∥∇F (x∗ , y ∗ )∥∗,op =

Let M :=

βI
−B ⊤

1
α+β



βI
−B ⊤

B
βI


,

B := P ∗1/2 AQ∗1/2 .

2


B
. Then
βI
 2
β I + BB ⊤
M M=
0
⊤


0
,
β2I + B⊤B

and therefore
∥M ∥22 = ∥M ⊤ M ∥2 = β 2 + ∥B∥22
17

=⇒

∥M ∥2 =

q

β 2 + ∥B∥22 .


## Page 18

Revisiting Regularized Policy Optimization for Stable and Efficient Reinforcement Learning in Two-Player Games

Consequently,
1
α+β

q

⇐⇒

∥B∥22 < α(α + 2β),

∥∇F (x∗ , y ∗ )∥∗,op =

β 2 + ∥B∥22 .

Thus ∥∇F (x∗ , y ∗ )∥∗,op < 1 is equivalent to
β 2 + ∥B∥22 < (α + β)2

which is exactly (18). By Lemma C.7, F is locally linearly convergent around (x∗ , y ∗ ) under ∥ · ∥∗ . Moreover,
logandσ
 
σ
log
∗ ∗
∗ ∗
are locally Lipschitz around (p , q ) and (x , y ), respectively. Hence, by the composition identity f =
◦F ◦
,
σ
log
f is locally linearly convergent around (p∗ , q ∗ ).
Corollary C.9. Under the same definitions as in Theorem C.8, the regularized policy update rule is locally linearly
convergent to the unique fixed point if the following condition is satisfied:
α(α + 2β) >

1
∥A∥22 .
4

(19)

Proof. Recall the definition B = P ∗1/2 AQ∗1/2 from the proof of Theorem C.8. Using the submultiplicativity of the
spectral norm, we have
∥B∥2 ≤ ∥P ∗1/2 ∥2 ∥A∥2 ∥Q∗1/2 ∥2 .
p
Note that for any positive semidefinite matrix M , ∥M 1/2 ∥2 = ∥M ∥2 . From Lemma C.6, we have the bounds ∥P ∗ ∥2 ≤
1/2 and ∥Q∗ ∥2 ≤ 1/2. Substituting these into the inequality yields
r
r
1
1
1
∥A∥2
= ∥A∥2 .
∥B∥2 ≤
2
2
2
Squaring both sides, we obtain
∥B∥22 ≤

1
∥A∥22 .
4

Therefore, the condition provided in the corollary,
1
∥A∥22 < α(α + 2β),
4
is sufficient to guarantee
∥B∥22 < α(α + 2β),
which satisfies the sufficient condition for local linear convergence (18) in Theorem C.8.
Theorem C.8 extends to general-sum settings as follows.
Theorem C.10 (General-sum extension of local linear convergence). Let α, β ∈ R>0 , A1 , A2 ∈ Rm×n , and define




f : int∆m × int∆n → int∆m × int∆n
by

 
A1 q + β log p
 
σ

p
α+β

 .
f
=
 A⊤

p
+
β
log
q
q
2
σ
α+β
Let (p∗ , q ∗ ) ∈ (int∆m ) × (int∆n ) be a fixed point of f , and define
P ∗ := diag(p∗ ) − p∗ p∗ ⊤ ,

Q∗ := diag(q ∗ ) − q ∗ q ∗ ⊤ ,

B1 := P ∗1/2 A1 Q∗1/2 ,

∗1/2
B2 := Q∗1/2 A⊤
.
2P

If


βIm
B2

B1
βIn



then f is locally linearly convergent around (p∗ , q ∗ ).
18

< α + β,
2


## Page 19

Revisiting Regularized Policy Optimization for Stable and Efficient Reinforcement Learning in Two-Player Games

Proof. Let
Πm := Im −

1
1m 1⊤
m,
m

Πn := In −

1
1n 1⊤
n,
n

⊥
⊥
⊥
and define F : 1⊥
m × 1n → 1m × 1n by



A1 σ(y) + βx
 

 Πm
x
α+β
.
F
:= 

 A⊤
σ(x)
+
βy
y
2
Πn
α+β
With (x∗ , y ∗ ) := (Πm log p∗ , Πn log q ∗ ), we have σ(x∗ ) = p∗ , σ(y ∗ ) = q ∗ , and (x∗ , y ∗ ) is a fixed point of F . Moreover,
by shift invariance of softmax,
 


σ
Πm log
.
f=
◦F ◦
σ
Πn log
At (x∗ , y ∗ ), using ∇σ(x∗ ) = P ∗ and ∇σ(y ∗ ) = Q∗ ,
1
∇F (x , y ) =
α+β
∗

∗



βIm
∗
Πn A⊤
2P


Πm A1 Q∗
.
βIn

⊥
On 1⊥
m × 1n , Πm , Πn act as identities, so for z = (x, y) in this subspace,


1
βx + A1 Q∗ y
.
∇F (x∗ , y ∗ )z =
∗
α + β A⊤
2 P x + βy

Define the weighted norm
 
p
x
:= x⊤ P ∗ x + y ⊤ Q∗ y.
y ∗
∗1/2
⊥
x, v := Q∗1/2 y. Then
Since P ∗ , Q∗ are positive definite on 1⊥
m , 1n , this is a norm. Let u := P
 
u
∥z∥∗ =
v 2

and
∥∇F (x∗ , y ∗ )z∥∗ =
Hence

1
α+β

1
∥∇F (x , y )∥∗,op =
α+β
∗

∗



 
u
.
v 2

βIm
B2

B1
βIn


βIm
B2

B1
βIn


< 1.
2

By Lemma C.7, F is locally linearly convergent around (x∗ , y ∗ ): there exist ε > 0, r ∈ (0, 1) such that
∥F k (z) − z ∗ ∥∗ ≤ rk ∥z − z ∗ ∥∗
for all z with ∥z − z ∗ ∥∗ < ε, where z ∗ := (x∗ , y ∗ ).
Finally, (Πm log, Πn log) and (σ, σ) are locally Lipschitz around (p∗ , q ∗ ) and (x∗ , y ∗ ), respectively. Therefore, there exist
constants C1 , C2 > 0 and a neighborhood U of (p∗ , q ∗ ) such that for all (p0 , q0 ) ∈ U , Since (Πm log, Πn log) ◦ (σ, σ) = id
⊥
k
k
on 1⊥
m × 1n , we have f = (σ, σ) ◦ F ◦ (Πm log, Πn log) for all k ≥ 0.
f k (p0 , q0 ) − (p∗ , q ∗ ) 2 ≤ C2 rk C1 ∥(p0 , q0 ) − (p∗ , q ∗ )∥2 .
Thus f is locally linearly convergent around (p∗ , q ∗ ).
Remark C.11. Extending Theorem C.8, Theorem C.10, and Corollary C.9 to multi-player games is challenging. Two-player
games use a two-dimensional payoff matrix, whereas three or more players require a higher-order payoff tensor. The
contraction-mapping approach may remain effective, but analyzing the higher-order mapping requires extending the current
proof framework beyond the Jacobian-based block-matrix analysis used here.
19


## Page 20

Revisiting Regularized Policy Optimization for Stable and Efficient Reinforcement Learning in Two-Player Games

C.2. Finite-Length Games
Theorem C.12 (Convergence of KLENT under bounded episode length). Assume that there exists Tmax such that the
terminal step T always satisfies T ≤ Tmax . Then the KLENT policy converges to an entropy-regularized optimal policy that
satisfies
 π

Q (s, a)
π(a|s) ∝ exp
,
α > 0.
α
Proof. We use mathematical induction together with a multi-stage convergence argument. Assign to each state s an index
defined as ”the maximum number of steps required to reach a terminal state from s.” Because we assume the existence of
Tmax , this index can be assigned to every state. For each state s, let πn (·|s) denote the policy after the n-th update.
Step 1. Base case: index = 1: If the index of s is 1, then from s the next state must be terminal. Hence the value of the next
state is fully determined by the environment reward, and, after sufficiently many updates, the action-value estimate at s
converges to that value. In particular, after sufficiently many updates, Qθ (s, a) has converged to Qπ (s, a) for each action a.
Fix a reference action aref with πn (aref |s) > 0 and define
zn (a) := log

πn (a|s)
.
πn (aref |s)

Taking the log-ratio of Equation 3 for a and aref gives
log

πn+1 (a|s)
= log
πn+1 (aref |s)
=

1
Zn (s) exp
1
Zn (s) exp





Qπ (s,a)+β log πn (a|s)
α+β



Qπ (s,aref )+β log πn (aref |s)
α+β



Qπ (s, a) − Qπ (s, aref ) + β(log πn (a|s) − log πn (aref |s))
.
α+β

By the definition of zn (a), this is equivalent to
zn+1 (a) =

β
Qπ (s, a) − Qπ (s, aref )
zn (a) +
,
α+β
α+β

whose explicit solution is

zn (a) = z∗ (a) +

β
α+β

n


z0 (a) − z∗ (a) ,

z∗ (a) =

Qπ (s, a) − Qπ (s, aref )
.
α

Therefore zn (a) → z∗ (a), and after normalization πn (·|s) converges to the desired Boltzmann policy.
Step 2. Induction step: Assume that, for all states whose indices are at most k, both the policy and the action-value estimates
have converged. Consider a state whose index is k + 1. By the same argument as in the base case, after sufficiently many
updates, the action-value estimate at that state converges to Qπ , and the same logit-recurrence argument implies that the
policy at that state converges to the desired Boltzmann form.
By induction, the claim holds for all states.
Remark C.13. The proof of Theorem C.12 relies primarily on a bounded horizon and backward induction, and depends less
on the two-player zero-sum structure. This suggests that the argument may naturally extend to multi-player general-sum
settings.
Remark C.14. Our current proof for finite-horizon games is based on backward induction and relies on the existence of
Tmax , so it does not directly extend to infinite-horizon games. Therefore, a theoretical extension to infinite-horizon games
would likely require a different analytical framework, for example one incorporating discounting or a stochastic horizon.

D. Details on Count Up Game
In this section, we report the details of experiments on count up game. In two-player games, quantal response equilibrium
(McKelvey & Palfrey, 1995) is defined as a policy which satisfies the following equation:
π(a|s) =

1
exp(Qπ (s, a)/α).
Z(s)
20


## Page 21

Revisiting Regularized Policy Optimization for Stable and Efficient Reinforcement Learning in Two-Player Games

Sokota et al. (2022) have provided a theoretical analysis on the combination of KL and entropy regularization, and it suggests
that the convergence limit of this combination is the quantal response equilibrium. To verify this expectation, we have
conducted experiments on a simple small-scale game, namely, the count-up game. The rule is defined as follows.
Formal Rule Let us consider a two-player sequential zero-sum game. Let N and k be positive integers. The state space is
non-negative integers S = {0, 1, 2, . . . } and the action space is positive integers up to k: A = {1, . . . , k}. The initial state
S0 is always 0, and the state transition, termination, and rewards are defined as follows.

• Transition: The next state is defined as St+1 = St + At .
• Termination: The game terminates when St + At ≥ N .

• Rewards: The reward is defined as follows:
(
1
r(St , At ) =
0

if St + At ≥ N
otherwise

Interpretation of the Rule This rule can be interpreted as follows. There are two players and they declare the number
of St+1 alternately. Let N = 7 and k = 2, for example. Then, the first player can declare 1 or 2, and the next player can
declare a number that is larger by 1 or 2 than the previously declared number. If a player declares a number which is equal
to or larger than 7, the player wins the game.
In this simple and small-scale game, we analyze the convergence limit of KLENT. Below, we assume that N = 7 and k = 2
unless otherwise described.
Optimal Strategy

The optimal strategy of this game can be calculated in a backward manner as Table 3.
Table 3. Optimal strategy in the count up game.

State St

Optimal Strategy

6
5
4
3
2
1
0

Win with At = +1 or + 2.
Win with At = +2.
Lose anyway.
Win with At = +1.
Win with At = +2.
Lose anyway.
Win with At = +1.

Quantal Response Equilibrium In this game, quantal response equilibrium can also be calculated in a backward manner.
We have calculated them for α = 0.03 and α = 1.0. The results are shown in Figure 11. It can be observed that the
equilibrium of α = 0.03 is close to the optimal strategy in Table 3, and that of α = 1.0 is a softer policy.
Convergence Limit of KLENT We have run the KLENT algorithm on this game, especially with α = 1.0. The evolution
of learned policy and action values is shown in Figure 12. The results confirm the expectation that KLENT converges to the
quantal response equilibrium.
21


## Page 22

π(a|s)

action

Q(s, a)

action

Revisiting Regularized Policy Optimization for Stable and Efficient Reinforcement Learning in Two-Player Games
α = 0.03

α = 1.0

state

state

Figure 11. Quantal response equilibrium in the count-up game.

After 0 episodes

After 100 episodes

After 500 episodes

After 1000 episodes

After 2000 episodes

action

Q(s, a)

action

π(a|s)

Converges to QRE of α=1

state

state

state

state

state

Figure 12. The evolution of learned policy and action values of KLENT in the count-up game. The results show that KLENT converges to
the quantal response equilibrium.

Part III: Details of Experiments
E. Experimental Setup Details
We explain the detailed experimental setup in this section. For performance evaluation, we used the baseline opponent
provided by Pgx as an anchored opponent. This anchored opponent selects actions stochastically based on its policy. The
evaluated methods used deterministic policies by setting the temperature parameter to zero for softmax policies and ϵ to zero
for ϵ-greedy policies. In particular, the KLENT uses the greedy policy corresponding to the output π of the policy network.
In the evaluation, all agents select actions without search unifying their test-time computational resources2 . The evaluation
was conducted by playing 1024 matches against the anchored opponent, and the win rate was plotted on the vertical axis
of the graph. Draws were treated as half-wins. The horizontal axis represents the total number of simulator evaluations
during training, which includes all interactions with the environment simulator such as rollouts in tree search. This choice is
consistent with prior literature that measures computational cost in terms of simulator evaluations, as seen in studies such as
KataGo (Wu et al., 2020). Methods closer to the upper-left in the graph are interpreted as more efficient, achieving higher
performance with fewer simulator accesses. For each method, experiments were conducted using three random seeds, and
the mean and standard deviation of the obtained metrics were displayed on the graph.

F. Implementation Details
This section describes the implementation details used in the experiments. For model-based methods, AlphaZero, TRPO
AlphaZero, and Gumbel AlphaZero, we used open-source implementations provided by Mctx (Danihelka et al., 2022) and
Pgx (Koyamada et al., 2023). Each iteration performed self-play in parallel across 1024 threads, with each thread executing
up to 256 state transitions. If a game ended before 256 steps, a new game state was immediately initialized to continue
the threads. Monte Carlo tree search was conducted for decision-making with a simulation budget of 32 for each action
selection.
For model-free methods, including PPO, DQN, and our agent KLENT, self-play was similarly conducted in parallel across
1024 threads, but with each thread executing up to 2048 state transitions without search. The process for initializing new
2

For search-based evaluations, please refer to Appendix M and N.

22


## Page 23

Revisiting Regularized Policy Optimization for Stable and Efficient Reinforcement Learning in Two-Player Games

games upon completion was the same as for model-based methods. The hyperparameters of our agent KLENT were set
as (α, β, λ) = (0.03, 0.1, e−1/8 ), as specified in Appendix E. The hyperparameters for PPO and DQN were determined
referring to the implementation in Stable-Baselines3 (Raffin et al., 2021). For PPO, the regularization applied a clipping
method to impose proximity, with the clipping ratio set to 0.2. The Generalized Advantage Estimator (GAE) in PPO used
the same λ = e−1/8 as KLENT. In the case of DQN, the ϵ-greedy policy started with an ϵ value of 1.0, which was linearly
reduced to 0.05 over the first 108 simulator evaluations, and fixed at 0.05 thereafter.
The network architecture was consistent across all methods and based on ResNetV2 (He et al., 2016). The number of hidden
layer channels was set to 128, for 6 residual blocks. Policy, state-value, and action-value heads were added as required by
each method. Table 4 summarizes the inclusion of these heads for each method. The network takes a state observation as an
input, with the policy head and action-value head outputting |A|-dimensional vectors, and the state-value head outputting a
scalar value. Due to variations in input and output shapes depending on the games and methods, the number of parameters
varied slightly but remained within the range of 1.7 to 2.1 million across all experimental settings. Training of the networks
was conducted with a batch size of 4096, a learning rate of 0.001, and the Adam optimizer (Kingma & Ba, 2015).
Table 4. Summary of the network heads included for each method.

KLENT
AlphaZero
TRPO AlphaZero
Gumbel AlphaZero
DQN
PPO

Policy Head

State-Value Head

Action-Value Head

Yes
Yes
Yes
Yes
No
Yes

No
Yes
Yes
Yes
No
Yes

Yes
No
No
No
Yes
No

G. Sensitivity Analysis of Hyperparameters in KLENT
This section examines the performance variation of KLENT with respect to changes in the hyperparameters α, β, λ.
Specifically, for 9x9 Go, we conducted experiments on 27 combinations of hyperparameter values as follows: (α, β, λ) ∈
{0.01, 0.03, 0.1} × {0.03, 0.1, 0.3} × {e−1/4 , e−1/8 , e−1/16 }. For each combination, we used three random seeds and
calculated the average win rate against the anchored opponent during the training steps between 600 and 800 million
simulator evaluations. The results are shown in Figure 13. Other experimental settings follow those described in Section 6.

Figure 13. The results of sensitivity analysis in 9x9 Go.

When the coefficients of KL regularization and entropy regularization were both set to small values, specifically (α, β) =
(0.01, 0.03), a notable decline in performance was observed. This is likely due to the improved policy, defined by Equation
3, becoming overly sharp. These results suggest that the regularization coefficients need to be set to sufficiently large and
appropriate values. On the other hand, within the range of experiments conducted, the performance appears to be robust to
variations in the time constant of λ-returns.
23


## Page 24

Revisiting Regularized Policy Optimization for Stable and Efficient Reinforcement Learning in Two-Player Games

H. Experimental Comparison of Network Architectures
In the main paper, we used the AlphaZero-style shared-backbone separate-heads architecture throughout in order to compare
RL algorithms under a common setup. However, we agree that the reviewer’s question is important, and we therefore
conducted additional experiments on 9x9 Go with the following two architectures.
• (i) shared-backbone single-head: a single-network variant where policy and action-value fully share one output
representation, with both training losses applied to that shared head.
• (ii) separate-backbones separate-heads (2x Computation Cost): a fully separated two-network variant with independent
backbones and heads for policy and action-value, so that no internal representation is shared.
All other configurations were kept identical to those of the original KLENT. Table 5 summarizes the results.
Table 5. The results of experimental comparison of network architectures in 9x9 Go. Columns represent training simulator evaluations
and percentages denote win rates against the anchored baseline.

Architecture

200M

400M

600M

800M

(i) Shared-Backbone Single-Head
(ii) Separate-Backbones Separate-Heads (2x Computation Cost)
(Original KLENT) Shared-Backbone Separate-Heads

3%
61 %
53 %

2%
85 %
80 %

1%
87 %
85 %

1%
89 %
89 %

First, variant (i) shows that fully sharing an output representation for policy and action-value is substantially less effective in
our setting. This suggests that, although the two quantities are closely related, a single shared head can be too restrictive to
effectively learn them. We also tested an EMA-based version of this design, but observed no improvement. These results
indicate that separating the policy and action-value heads is beneficial here.
Second, for (ii), the comparison should be made in terms of computation cost. At the same number of simulator evaluations,
variant (ii) shows a higher win rate in the early stages of training than the original shared-backbone separate-heads
architecture, with both reaching the same win rate at 800M evaluations. However, variant (ii) requires about twice as
much computation time per evaluation because it trains two independent networks. When comparing these performances at
equivalent compute budgets, the original shared-backbone separate-heads architecture at 400M (80%) and 800M (89%)
evaluations achieves higher win rates than variant (ii) at 200M (61%) and 400M (85%) evaluations, respectively. Therefore,
we consider that the shared-backbone design is still more effective from the perspective of computational efficiency for
training.

I. Experimental Comparison with Other Regularized Policy Optimization Approaches
We compared KLENT with closely related regularized policy optimization alternatives in 9x9 Go. Apart from PPO
(Schulman et al., 2017), which is already included in the main paper as a representative regularized policy optimization
baseline, we further evaluated the following two approaches:
• Forward-KL: a variant of KLENT using forward-KL regularization.
• Entropy Reward: a variant of KLENT using entropy-only regularization, with entropy incorporated into return
calculation.
Table 6. The results of experimental comparison with other regularized policy optimization approaches in 9x9 Go. Columns represent
training simulator evaluations and percentages denote win rates against the anchored baseline.

Method

200M

400M

600M

800M

Forward-KL
Entropy Reward
KLENT

29%
5%
53%

54%
8%
80%

56%
13%
85%

61%
14%
89%

24


## Page 25

Revisiting Regularized Policy Optimization for Stable and Efficient Reinforcement Learning in Two-Player Games

The results in Table 6 show that KLENT consistently performs best among these closely related regularized policy
optimization variants. We believe they support that the reverse-KL + entropy design in KLENT is not an arbitrary
combination of known techniques, but an empirically effective design choice for efficient self-play learning in board games.
We also evaluated Discrete SAC (Christodoulou, 2019) and V-MPO (Song et al., 2020), which are discrete counterparts of
SAC (Haarnoja et al., 2018) and MPO (Abdolmaleki et al., 2018), but learning remained unstable in 9x9 Go and neither
exceeded a 1% win rate after 800M evaluations. While we do not claim these methods are universally ineffective, these
results suggest that obtaining strong self-play performance with standard model-free regularized RL methods is non-trivial.

J. Experimental Comparison with Recent Model-Free Approaches
We ran additional experiments with two recent model-free approaches: Munchausen DQN (Vieillard et al., 2020b) and
GRPO (Shao et al., 2024), which are prominent in discrete action domains such as Atari and the language domain.
Table 7. The results of experimental comparison with recent model-free approaches in 9x9 Go. Columns represent training simulator
evaluations and percentages denote win rates against the anchored baseline.

Method

200M

400M

600M

800M

Munchausen DQN
GRPO
KLENT

8%
1%
53 %

5%
1%
80 %

3%
2%
85 %

2%
3%
89 %

The results in Table 7 show that KLENT consistently achieves higher win rates than these recent model-free baselines.

K. Additional Evaluation on the Reliability of the AlphaZero Implementation
K.1. Reliability of the Pgx Implementation as a Baseline
In this study, we adopt the Pgx implementation as the baseline for AlphaZero-family methods. The original AlphaZero
implementation by its authors is not publicly available. Similarly, for Gumbel AlphaZero, only the MCTS technique has
been released through the Mctx library, and the full training pipeline is not open-sourced. Therefore, reproducing the full
experimental setup of AlphaZero-family methods requires either relying on third-party open-source implementations or
building one from scratch. To the best of our knowledge, Pgx is the only open-source implementation that satisfies all of the
following criteria:
• Peer-reviewed implementation: Pgx was accepted to the NeurIPS 2023 benchmark track, indicating that its experimental setup has undergone peer review.
• Evaluated across multiple environments: Pgx has been tested on five different board games, not just a single domain.
This suggests that the implementation is robust and not reliant on environment-specific tricks.
• Performance comparison against other agents: According to the Pgx paper, its baseline agent outperforms pachi,
a reasonably strong Go engine.
• Use of the Mctx library for MCTS: Pgx utilizes the Mctx library for its MCTS technique, ensuring consistency with
the Gumbel AlphaZero implementation, which was developed by some of the original AlphaZero authors.
For these reasons, we consider Pgx to be a reliable and robust open-source implementation of AlphaZero-family methods,
and adopt it as the baseline in our experiments.
K.2. Performance Comparison with Other Implementations
To strengthen the credibility of the AlphaZero and baseline implementations used in this study, we conducted a comparative
evaluation against a well-known open-source implementation available at https://github.com/suragnair/alpha-zero-general.
This repository provides pretrained models for several games, including 8×8 Othello. We used the provided checkpoint file
25


## Page 26

Revisiting Regularized Policy Optimization for Stable and Efficient Reinforcement Learning in Two-Player Games

pretrained models/othello/8x8 100checkpoints best.pth.tar to construct an evaluation agent. We
conducted a round-robin tournament involving the following four agents, where each pair played 100 games. Draws were
counted as 0.5 wins for each agent.
• Random: An agent that selects legal moves uniformly at random.
• AlphaZero-General: An agent that follows the policy from the above checkpoint of alpha-zero-general.
• Pgx Baseline: The baseline agent used throughout our experiments.
• Pgx’s AlphaZero: Our implementation of AlphaZero using the Pgx framework, trained with 800 million simulator
evaluations.
The number of wins for each agent against the others is shown in Table 8. Each cell indicates the number of wins achieved
by the row agent when playing against the column agent. As shown in the table, AlphaZero-General achieves a 97% win
Table 8. Win rates among AlphaZero implementations and baselines in Othello.

Random
AlphaZero-General
Pgx Baseline
Pgx’s AlphaZero

Random

AlphaZero-General

Pgx Baseline

Pgx’s AlphaZero

–
97 %
100 %
97 %

3%
–
83 %
87 %

0%
17 %
–
58 %

3%
13 %
42 %
–

rate against the random agent, confirming that it is significantly stronger than random. However, both the Pgx Baseline and
Pgx’s AlphaZero implementation clearly outperform AlphaZero-General, achieving win rates of 83% and 87% respectively.
These results support the reliability and strength of the implementations used in our experiments.

L. Extended Experiments on Rollout Counts and Training Budgets for AlphaZero
This section presents additional experiments to examine how AlphaZero’s performance is affected by the number of rollouts
per move and the total training budget.
L.1. Performance of AlphaZero with Varying Rollout Counts in 9x9 Go
AlphaZero performs Monte Carlo Tree Search (MCTS) at each move, where the number of rollouts corresponds to the
number of simulator evaluations used per search. We investigated how this parameter affects learning efficiency.
The experiments were conducted in the 9x9 Go environment, using rollout counts of 2, 4, 8, 16, 32, and 64. The total number
of simulator evaluations used during training was fixed at 200M, 400M, 600M, and 800M. Evaluation was performed by
measuring the win rate against a fixed baseline agent. Note that for a fixed training budget, increasing the rollout count
reduces the number of parameter updates, since each update consumes a number of simulator evaluations proportional to the
rollout count. This highlights a trade-off: deeper search per move comes at the cost of fewer parameter updates. The results
are shown in Table 9.
The results indicate that in 9x9 Go, setting the rollout count to around 8 leads to the most efficient learning for AlphaZero.
Nevertheless, even when the rollout count is optimized, KLENT achieves substantially higher performance under the same
training budget, highlighting its superior efficiency.
L.2. Performance of AlphaZero with Varying Rollout Counts in 19x19 Go
We also tuned the number of rollouts in 19x19 Go with values of 4, 16, 64, and 256. As shown in Figure 14, 16 rollouts
achieved the most efficient learning. Accordingly, we reported this result as the performance of AlphaZero in Figure 10 in
Section 6.3.
26


## Page 27

Revisiting Regularized Policy Optimization for Stable and Efficient Reinforcement Learning in Two-Player Games
Table 9. Performance of AlphaZero with different rollout counts (9x9 Go). Each entry shows the win rate (%) against the baseline agent.

Simulator Evaluations

200M

400M

600M

800M

AZ (2 rollouts)
AZ (4 rollouts)
AZ (8 rollouts)
AZ (16 rollouts)
AZ (32 rollouts)
AZ (64 rollouts)
(cf: KLENT)

7%
16 %
20 %
15 %
6%
5%
53 %

7%
35 %
39 %
28 %
13 %
7%
80 %

7%
51 %
56 %
42 %
20 %
11 %
85 %

8%
61 %
69 %
57 %
34 %
15 %
89 %

Figure 14. The results of rollout count tuning in 19x19 Go. 16 rollouts achieve the most efficient learning.

L.3. Performance of AlphaZero with Increased Training Budgets
We also conducted additional experiments to examine AlphaZero’s asymptotic performance by increasing the total training
budget. The experimental settings were the same as above, and the number of simulator evaluations was extended up to
4,800M. The results are presented in Table 10.
Table 10. Performance of AlphaZero under increased training budgets (9x9 Go). Each entry shows the win rate (%) against the baseline
agent.

Simulator Evaluations

800M

1,600M

2,400M

3,200M

4,000M

4,800M

AZ (2 rollouts)
AZ (4 rollouts)
AZ (8 rollouts)
AZ (16 rollouts)
AZ (32 rollouts)
AZ (64 rollouts)
(cf: KLENT)

8%
61 %
69 %
57 %
34 %
15 %
89 %

18 %
75 %
79 %
80 %
60 %
34 %
–

17 %
75 %
85 %
83 %
71 %
51 %
–

18 %
85 %
85 %
88 %
78 %
59 %
–

19 %
86 %
85 %
89 %
83 %
67 %
–

18 %
85 %
86 %
89 %
83 %
72 %
–

These results show that AlphaZero reaches approximately 89% win rate when the total training budget is increased to
around 3,200M to 4,000M simulator evaluations. This confirms the intuitive expectation that AlphaZero can achieve strong
asymptotic performance given sufficient training budget. At the same time, KLENT achieves comparable performance using
only 800 million simulator evaluations, which is approximately four to five times fewer than those required by AlphaZero,
underscoring its efficiency advantage.
27


## Page 28

Revisiting Regularized Policy Optimization for Stable and Efficient Reinforcement Learning in Two-Player Games

M. Strength Scaling with Additional Test-time Computation
Additional simulations during test time can improve the strength of agents. In this section, we investigate how performance
scales with the number of simulations for models trained with KLENT and those trained with Gumbel AlphaZero in 9x9
Go. For both methods, parameters trained with 800 million simulator evaluations are used. We adopt an off-the-shelf
Gumbel AlphaZero Monte Carlo Tree Search (MCTS) for test-time computation, applying the same procedure to both sets
of parameters. While Gumbel AlphaZero learns policy and state-value networks, KLENT trains policy and action-value
networks. To address this difference, for KLENT, the inner product of the policy and action-value is used as the state-value
estimate during MCTS. The anchored baseline opponent uses parameters provided by Pgx and runs with 800 simulations.
Koyamada et al. (2023) have reported that this agent has achieved 62 wins and 38 losses against Pachi (Baudiš & Gailly,
2011) with 10,000 simulations. We measure the win rates of the evaluated target agents, using either KLENT or Gumbel
AlphaZero parameters, under 0, 16, 32, 64, 100, 200, 400, and 800 simulations. Here, 0 indicates that the agent conducts
no search and deterministically chooses action solely based on its policy network. In this experiment, the evaluation is
conducted for 100 matches. The win rates are measured with three random seeds and the mean and the standard deviation
are plotted.
The results are shown in Figure 15, where the horizontal axis represents the number of simulations and the vertical axis
represents win rates against the anchored baseline. KLENT demonstrates that it can effectively scale its strength with
test-time computation. In this experiment, we calculate the state-values from policy and action-value estimates as
V π (s) =

X

π(a|s)Qπ (s, a),

a

which is based on the policy π we actually use for rollout.

Figure 15. Performance changes with increased test-time computation budget. The simulation budget of the anchored baseline opponent
is fixed at 800. The horizontal axis represents the simulation budget for the evaluated agents, while the vertical axis shows their win rate
against the anchored opponent. The results demonstrate that agents using parameters trained with KLENT can scale their strength as the
number of test-time simulations increases.

Wall-clock Inference Time: An evaluation with equal wall-clock search time is a fair condition for performance
comparison. Actually, as we use the same ResNet architecture for each method, the wall-clock search time is proportional
to the test-time rollout count. Therefore, the equal wall-clock search time comparison is equivalent to our equal rollout
count comparison. To further verify this point, we have measured the wall-clock time spent for each action selection and
summarized in the following table.
The results show there is no significant difference between wall-clock inference time of Gumbel AlphaZero and KLENT +
test-time MCTS. Therefore, we conclude that the evaluation with fixed rollout counts is equivalent to equal wall-clock time
evaluation.
28


## Page 29

Revisiting Regularized Policy Optimization for Stable and Efficient Reinforcement Learning in Two-Player Games
Table 11. Test-time rollout counts and wall-clock inference time.

Rollout Count
0
16
32
64
100
200
400
800

Gumbel AlphaZero
(7.128 ± 0.400) × 10−4
(2.601 ± 0.013) × 10−2
(5.403 ± 0.019) × 10−2
(1.093 ± 0.006) × 10−1
(1.732 ± 0.007) × 10−1
(3.435 ± 0.010) × 10−1
(6.918 ± 0.041) × 10−1
(1.391 ± 0.009) × 100

KLENT + Test-Time MCTS
(7.157 ± 0.084) × 10−4
(2.603 ± 0.012) × 10−2
(5.359 ± 0.026) × 10−2
(1.100 ± 0.005) × 10−1
(1.734 ± 0.007) × 10−1
(3.444 ± 0.017) × 10−1
(6.970 ± 0.021) × 10−1
(1.389 ± 0.004) × 100

Table 12. The results of head-to-head matches against GnuGo and Pachi.

Anchored Opponent

Winrate of KLENT’s side

GnuGo (Level 10)
Pachi (10K rollouts)

100 %
81 %

N. Head-to-Head Matches
N.1. Evaluation against Pachi and GnuGo in 9x9 Go
In the domain of 9x9 Go, we conducted additional head-to-head experiments against GnuGo and Pachi, which are baselines
confirmed to have been used in prior studies. The detailed configurations of these agents are provided below.
• Evaluated Agent
– KLENT: The model trained with KLENT. Similarly to Appendix M, Gumbel AlphaZero was employed as the
search algorithm at test time, with the number of rollouts set to 2,000 (approximately two seconds per move).
For the neural network parameters, we used the model trained by KLENT with 800M simulator evaluations.
While the MCTS in Gumbel AlphaZero requires estimates of the policy and state value, KLENT’s neural network
estimates the policy and action values. To account for this difference, we used the inner product of the policy and
action-value predictions as the state-value estimate.
• Anchored Opponent
– GnuGo (Bump et al., 2005): A classical and lightweight MCTS-based Go engine. The strength level was set to 10
(the strongest level), following the evaluation setting in prior work (Hessel et al., 2021).
– Pachi (Baudiš & Gailly, 2011): A fairly strong MCTS-based Go engine. This program has been reported to have
the strength of a KGS 7-dan player in 9x9 Go (Baudiš & Gailly, 2018), which corresponds to the top 0.5–1% of
players on Kiseido Go Server. The strength was set by configuring the MCTS rollout count to 10,000, consistent
with the evaluation settings in prior work (Hessel et al., 2021; Danihelka et al., 2022; Koyamada et al., 2023).
Under these conditions, we conducted 100 games, and the win rate of KLENT is presented in Table 12. These results
demonstrate the win rates against agents that have been used for evaluation in prior studies, and we believe they can serve as
one of the credible reference points.
N.2. Head-to-Head Match against AlphaZero in 19x19 Go
We additionally conducted direct head-to-head matches between the final checkpoints trained in Section 6.3. In this setting,
the evaluation used MCTS with 800 rollouts per move. The AlphaZero checkpoint was trained with 16 rollouts, which was
the strongest among the tested settings. Under this protocol, KLENT won all evaluation games, yielding a 100% win rate
against AlphaZero trained with the same simulator budget. These result also support that KLENT can achieve efficient
learning under a fixed training budget.
29


## Page 30

Revisiting Regularized Policy Optimization for Stable and Efficient Reinforcement Learning in Two-Player Games

O. Performance Comparison in Elo Ratings
While win rate was used as the primary metric for comparing trained agents in the main paper, for reference, we provide Elo
scores in Figure 16. Specifically, we fix the Elo score of the Pgx baseline agent at R0 = 1000, and apply the following
standard formula for Elo rating:
 
W
R = 400 log10
+ R0 ,
L
where W denotes the win rate against the Pgx baseline and L = 1 − W is the corresponding loss rate. Since the mapping
from win rate to Elo is monotonic, this transformation does not alter our primary claim that KLENT outperforms the
baselines under a fixed computational budget. However, Elo scores must be interpreted with care, as they are highly sensitive
to the composition of the tournament pool. Indeed, in our preliminary experiments, we observed that Elo ratings of fixed
agents could vary significantly when the set of evaluated agents is modified. This sensitivity has also been pointed out in
prior works (Balduzzi et al., 2018; Liu et al., 2025; Lanctot et al., 2025). These studies highlight that Elo ratings can be
manipulated by adding redundant or biased agents, even when anchor points are fixed. Therefore, cross-paper comparisons
of Elo scores require identical tournament configurations, which is difficult in our case since neither the full tournament
details of the Pgx implementation nor those of Gumbel AlphaZero are publicly available. For this reason, we present Elo
scores only as supplementary information.

Figure 16. Performance comparison in Elo scores. Win rates are converted by fixing the Pgx baseline to Elo 1000. Note that Elo-based
cross-paper comparisons are unreliable due to sensitivity to tournament configurations.

P. Computational Requirements
For overall experiments, we have spent approximately 2,000 GPU hours on NVIDIA A100 GPU in total to run the main
experiments in Figure 6 to 10. KLENT algorithm can be run on a single NVIDIA A100 GPU. This section describes the
computational and memory requirements of the algorithm.
Memory Usage KLENT stores improved policies in a replay buffer for reuse. In our experiments, memory usage was not
an issue on a single A100 GPU with 80 GB of memory. Even when memory becomes a limiting factor, this issue can be
30


## Page 31

Revisiting Regularized Policy Optimization for Stable and Efficient Reinforcement Learning in Two-Player Games

mitigated using a sparse representation. Since the improved policy assigns non-zero probabilities only to legal actions and
sets all others to zero, sparse storage formats can significantly reduce memory consumption.
To illustrate this, we collected states from 10,000 games played by baseline agents implemented with Pgx and computed the
average and maximum number of legal actions per game. The results are shown in Table 13.
Table 13. Statistics of legal actions collected from 10,000 games for each environment.

Game
Animal Shogi
Gardner Chess
9x9 Go
Hex
Othello

Action Space Size

Mean Legal Actions

Max Legal Actions

132
1,225
82
122
65

7.5
9.5
42.3
90.6
8.0

36
40
82
121
22

These results indicate that the number of legal actions is often much smaller than the full action space. Therefore, sparse
representations provide an effective solution in memory-constrained settings.
Computation Time One of KLENT’s strengths lies in its training efficiency. For example, in the 9x9 Go environment,
KLENT reduced the time required to surpass the baseline agent by more than 25% compared to Gumbel AlphaZero and
AlphaZero.
This efficiency stems from KLENT requiring fewer simulator interactions and neural network evaluations per training
sample. As a result, it offers practical advantages in terms of wall-clock training time and computational cost.

Part IV: Further Discussions
Q. Extension to Stochastic Environments
In our experiments, we focused on the five board games in Table 1, all of which have deterministic state transitions. However,
the formulation of KLENT assumes only a finite-action MDP and does not require deterministic transitions. Therefore, we
consider that KLENT can be naturally applied to stochastic environments, and such applications are an important future
research direction.

R. Extension to Continuous Action Spaces
In finite-action settings, the updated policy is obtained by explicitly normalizing the right-hand side of Equation 3. However,
in continuous action spaces, this normalization becomes intractable due to the integral required for the partition function, and
an alternative approach is needed. A natural extension is a sampling-based update, which weights actions sampled from the
current policy πθ based on Qθ and πθ to approximate the distribution. This idea conceptually aligns with MPO (Abdolmaleki
et al., 2018), which carries out policy improvement through weighted empirical distributions over sampled actions. We
therefore consider that a sampling-based approximation is a feasible candidate for extending KLENT to continuous action
spaces.

31
