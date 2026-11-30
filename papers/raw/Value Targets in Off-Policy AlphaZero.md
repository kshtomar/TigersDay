## Page 1

Value targets in off-policy AlphaZero
Citation for published version (APA):
Willemsen, D., Baier, H., & Kaisers, M. (2022). Value targets in off-policy AlphaZero: A new greedy backup.
Neural Computing and Applications, 34(3), 1801-1814. https://doi.org/10.1007/S00521-021-05928-5

Document license:
TAVERNE
DOI:
10.1007/S00521-021-05928-5
Document status and date:
Published: 01/02/2022
Document Version:
Publisher’s PDF, also known as Version of Record (includes final page, issue and volume numbers)
Please check the document version of this publication:
• A submitted manuscript is the version of the article upon submission and before peer-review. There can be
important differences between the submitted version and the official published version of record. People
interested in the research are advised to contact the author for the final version of the publication, or visit the
DOI to the publisher's website.
• The final author version and the galley proof are versions of the publication after peer review.
• The final published version features the final layout of the paper including the volume, issue and page
numbers.
Link to publication

General rights
Copyright and moral rights for the publications made accessible in the public portal are retained by the authors and/or other copyright owners
and it is a condition of accessing publications that users recognise and abide by the legal requirements associated with these rights.
• Users may download and print one copy of any publication from the public portal for the purpose of private study or research.
• You may not further distribute the material or use it for any profit-making activity or commercial gain
• You may freely distribute the URL identifying the publication in the public portal.
If the publication is distributed under the terms of Article 25fa of the Dutch Copyright Act, indicated by the “Taverne” license above, please
follow below link for the End User Agreement:
www.tue.nl/taverne

Take down policy
If you believe that this document breaches copyright please contact us at:
openaccess@tue.nl
providing details and we will investigate your claim.

Download date: 30. Nov. 2026

## Page 2

Neural Computing and Applications (2022) 34:1801–1814
https://doi.org/10.1007/s00521-021-05928-5
(0123456789().,-volV)(0123456789().
,- volV)

S.I. : ADAPTIVE AND LEARNING AGENTS 2020

Value targets in off-policy AlphaZero: a new greedy backup
Daniel Willemsen1

•

Hendrik Baier1 • Michael Kaisers1

Received: 19 November 2020 / Accepted: 12 March 2021 / Published online: 16 June 2021
Ó The Author(s), under exclusive licence to Springer-Verlag London Ltd., part of Springer Nature 2021

Abstract
This article presents and evaluates a family of AlphaZero value targets, subsuming previous variants and introducing
AlphaZero with greedy backups (A0GB). Current state-of-the-art algorithms for playing board games use sample-based
planning, such as Monte Carlo Tree Search (MCTS), combined with deep neural networks (NN) to approximate the value
function. These algorithms, of which AlphaZero is a prominent example, are computationally extremely expensive to train,
due to their reliance on many neural network evaluations. This limits their practical performance. We improve the training
process of AlphaZero by using more effective training targets for the neural network. We introduce a three-dimensional
space to describe a family of training targets, covering the original AlphaZero training target as well as the soft-Z and A0C
variants from the literature. We demonstrate that A0GB, using a specific new value target from this family, is able to find
the optimal policy in a small tabular domain, whereas the original AlphaZero target fails to do so. In addition, we show that
soft-Z, A0C and A0GB achieve better performance and faster training than the original AlphaZero target on two
benchmark board games (Connect-Four and Breakthrough). Finally, we juxtapose tabular learning with neural networkbased value function approximation in Tic-Tac-Toe, and compare the effects of learning targets therein.
Keywords Reinforcement learning  Sample-based planning  AlphaZero  MCTS

1 Introduction
Mastering complex board games has been a long studied
topic in AI, as board games provide well-defined complex
challenges that allow for easy measurement of performance, and thus make for ideal AI testbeds. Over the past
decades, computers have been able to defeat human
champions on many of these games, such as Checkers [15]
(1994), Chess [5] (1997) and more recently Go
[19] (2016). Algorithms for playing such games initially
relied on exhaustive search methods such as alpha-beta
pruning in combination with hand-crafted evaluation
functions. More recently, these exhaustive search methods
have been outperformed by Monte Carlo Tree Search

An abridged version of this work has previously been
presented at the Adaptive and Learning Agents workshop at
AAMAS 2020 [24]. This extended version introduces
additional results and performance analyses on the Tic-TacToe domain.
& Daniel Willemsen
J.Daniel.Willemsen@gmail.com
1

Centrum Wiskunde en Informatica, Amsterdam, Netherlands

(MCTS) and hand-crafted evaluations have given way to
deep neural networks (NNs). A successful example of this
is the AlphaZero approach [19–21]. In contrast to vanilla
MCTS, which performs rollouts for evaluating leaf nodes,
AlphaZero uses a policy-value net—a NN that provides
value estimates as well as policy priors to MCTS. MCTS
guided by this NN is used to generate data; the NN is
trained on this data to provide better estimates; and using
the improved NN, MCTS can in turn generate better
training data, in a mutually improving cycle. One way to
view this combination of NN and MCTS is as that of an
expert and an apprentice, where the apprentice (NN) continually learns new knowledge from the expert agent
(MCTS?NN), and is in turn able to improve the expert by
providing it with better estimates [1]. Even though these
algorithms are powerful, their interleaved training process
has proven to be computationally extremely expensive.
We argue that the training process of AlphaZero can be
improved by using more effective training targets for the
neural network. The value head of the neural network
provides estimates for the value of a given game position
for the current player to move, and needs a value target to
be trained on. AlphaZero uses game outcomes of self-play
as training targets. The self-play, however, incorporates

123

## Page 3

1802

non-greedy behaviour, which is necessary to explore the
state space during training. Therefore, these self-play game
outcomes are only accurate value targets if the final agent,
after training has ended, incorporates non-greedy exploration as well—AlphaZero behaves like an ‘‘on-policy’’
reinforcement learning algorithm (akin to SARSA). In
practice however, moves are selected greedily when the
trained solution is deployed, e.g. during tournament play.
This makes the ‘‘on-policy’’ training undesirable in two
ways:
1. Performance of AlphaZero is limited due to the value
network not converging to the true values for a greedy
policy that would be followed in a tournament setting.
2. Learned values and performance of AlphaZero are
sensitive to the amount of exploration and associated
hyperparameters (move selection temperature and
Dirichlet noise). The more exploration is added in
training, the more the value estimates deviate from the
true values for a greedy policy.
We propose a family of training targets for AlphaZero that
subsumes the original AlphaZero value target and others
from the literature. We select one specific new target,
resulting in AlphaZero with greedy backups (A0GB),
which allows AlphaZero’s value network to train on value
estimates valid for greedy play, improving playing strength
and training efficiency.
Replacing the self-play game outcomes with various
other targets has been explored in previous works [6, 12].
However, these papers did not remove exploration from the
value targets. Instead, they had different motives for using
alternative value targets. Moerland’s version of AlphaZero
aims to be suitable for continuous action spaces [12], while
Carlsson’s adaptation is motivated by the use of additional
samples from within the AlphaZero search tree [6]. The
value targets used in these papers are discussed in more
detail in Sect. 3. Even though these value targets are no
longer on-policy, they still have exploration incorporated
within them.
The remainder of this paper first introduces background
in Sect. 2, and then elaborates on our proposed off-policy
value target in Sect. 3, relating it to other value targets used
in the literature by introducing a family of value targets. In
Sect. 4, we show that this new value target allows a tabular

123

Neural Computing and Applications (2022) 34:1801–1814

version of AlphaZero to converge to an optimal policy
whereas other value targets fail to do so. In addition, we
demonstrate our value target on two larger board games
(Connect-Four, Breakthrough) and we analyze the performance in more depth on the medium sized Tic-Tac-Toe
domain. Finally, Sect. 5 provides the discussion and
conclusion.

2 Background
The AlphaZero algorithm builds on two primary components: Monte Carlo Tree Search (MCTS) to perform search
and deep neural networks (NN) for function approximation. In this section, we first give a brief overview of
MCTS. After this, in Sect. 2.2, we show how MCTS is
combined with NN in the AlphaZero algorithm. Finally, in
Sect. 2.3, we explain the differences between on- and offpolicy learning in reinforcement learning algorithms.

2.1 Monte Carlo Tree Search
MCTS is a best-first anytime search algorithm which, in its
vanilla form, uses Monte Carlo sampling to evaluate the
value of a state [7, 9]. The algorithm starts from a state s
for which the optimal action a is to be determined. Then,
over a number of simulations, a game tree is progressively
built, keeping track of the statistics of all nodes representing possible future states. A single simulation consists
of four phases [4]:
1. Selection: starting from the root node, a selection
policy is recursively applied to descend through the
tree until an unselected action is reached. This
selection policy has to maintain a balance between
exploiting nodes with high value estimates and
exploring less frequently visited nodes. A popular
selection policy is called Upper Confidence Bound
Applied to Trees (UCT) [9], which selects nodes based
on an upper confidence bound for the value estimates:
sﬃﬃﬃﬃﬃﬃﬃﬃﬃﬃﬃﬃﬃﬃﬃﬃﬃ!
lnðNðsÞÞ
ð1Þ
a ¼ argmax Qðs; a0 Þ þ cuct
0
Nðs; a0 Þ
a

## Page 4

Neural Computing and Applications (2022) 34:1801–1814

Here, Qðs; a0 Þ is the estimated value for selecting
action a0 from state s. cuct is a coefficient determining
the amount of exploration in the search. N(s) and
Nðs; a0 Þ are the visit counts of state s and the child node
associated with action a0 respectively.
2. Expansion: Typically one new node is added to the
search tree, below the newly selected action.
3. Simulation: Starting from the new node, a simulation
is run according to a rollout policy to produce an
outcome, or return, r. This rollout policy can be as
simple as selecting random actions at every step.
4. Backpropagation: The outcome is backpropagated
through the selected nodes to update their statistics.
This backpropagation is usually done by averaging the
final reward over the number of visits the node has
received:
Qðs; aÞ
Nðs; aÞ

ðNðs; aÞ  Qðs; aÞ þ r Þ
Nðs; aÞ þ 1
Nðs; aÞ þ 1

These simulation steps are repeated until the available
search time has ended. Finally, the root state’s action with
the highest visit count is returned as a recommendation for
execution. Typically, planning restarts in the resulting
state.

2.2 Combined searching and learning
This section explains how MCTS and NNs can be combined to improve the performance of MCTS, as done in the
AlphaZero line of algorithms. Vanilla MCTS relies on
Monte Carlo evaluations to get a value estimate of a state.
These value estimates can be inaccurate due to high variance. Instead, AlphaZero uses neural networks as function
approximators to estimate state values. NNs can be trained
in a supervised fashion, e.g. on a dataset of expert play.
One core insight that AlphaZero exploits is that this expert
play does not have to be human play. Rather, AlphaZero
uses a reinforcement learning approach where MCTS is
used as a policy improvement operator. In other words,

1803

MCTS is used to create stronger games than the neural
network itself would have been able to play. These stronger
game records can then be used to retrain the neural network, resulting in a cycle of self-improvement.
2.2.1 The self-play training loop
AlphaZero training consists of two main steps that are
performed in an iterative loop, as illustrated by Algorithm
1. The first step is to generate a set of training games
through self-play. For every move in these games, a tree
search is performed after which the next action is selected
probabilistically based on the visit counts at the root.
During search, the neural network is used in two ways.
First, instead of doing a Monte Carlo rollout to get a value
estimate when a new node is reached, the neural network
provides a value estimate, v^NN ðsÞ. Second, the policy output of the neural network, pNN ðsÞ, provides a vector of
prior action probabilities. This output guides the search
towards moves that the neural network predicts to be
promising. To do this, the policy output is incorporated in a
variant of the UCT formula, called PUCT [2], for action
selection during search as can be seen in Eq. 2. The states
visited by all training games s, the associated game results
y and the normalized MCTS visit counts of the root’s child
nodes (which we call pvisits ðsÞ) are then stored in a replay
buffer. The second step is to train the neural network on the
replay buffer. The policy head is trained to approximate
pvisits ðsÞ through a cross-entropy loss. Therefore, future
searches will be biased towards moves that are predicted to
be visited often. The value head is trained on the value
targets, y, in this case the final game outcome. This is done
using a mean squared error loss. An additional L2 regularization term is added to reduce overfitting of the NN
parameters, h. The complete loss function is given in Eq. 3.
pﬃﬃﬃﬃﬃﬃﬃﬃﬃ
NðsÞ
ð2Þ
PUCTðs; aÞ ¼ Qðs; aÞ þ cpuct  pNN ðajsÞ
Nðs; aÞ þ 1
l ¼ ðy  v^NN Þ2  pvisits ðsÞT log pNN ðsÞ þ wL2 jjhjj2

ð3Þ

123

## Page 5

1804

Neural Computing and Applications (2022) 34:1801–1814

2.2.2 Exploration in AlphaZero

pNN;noisy ðs; Þ ¼ ð1  fdir ÞpNN ðs; Þ þ fdir DirðaÞ

To achieve diversity in the tree search as well as in the
replay buffer, three types of exploration are present in the
AlphaZero training. First, there is the exploration associated with the PUCT parameter cpuct , as explained in Sect.
2.1. Second, Dirichlet noise is added to the prior probabilities of the root node’s children at the start of every
search, to ensure that every node has a nonzero chance of
being visited at least once during search. This modifies the
PUCT equation at a root node to Eq. 4, with pNN;noisy ðs; aÞ
as defined in Eq. 5. fdir 2 ½0; 1 and a 2 ð0; 1 are hyperparameters that control the amount and concentration of
Dirichlet noise, respectively.

Finally, after the search, the action to play is selected
probabilistically based on the exponentiated visit counts of
each of the root’s child nodes, following Eq. 6. The temperature s determines the amount of exploration in the
move selection in training games.

UCTroot ðs; aÞ ¼ Qðs; aÞ þ cpuct

pﬃﬃﬃﬃﬃﬃﬃﬃﬃ
NðsÞ
 pNN;noisy ðs; aÞ
Nðs; aÞ þ 1

123

ð4Þ

pAlphaZero ðs; aÞ / Nðs; aÞ1=s

ð5Þ

ð6Þ

2.2.3 Comparing AlphaZero, AlphaGo and Expert Iteration
The AlphaZero lineage of algorithms consists of a number
of sequentially developed algorithms. The first algorithm in
this series is AlphaGo [19], which is initially trained in a
supervised fashion on a dataset of human expert play .
After this, it improves its playing strength further through
self-play. This version has separate policy and value networks. The second algorithm in the series, AlphaGo Zero
[21], no longer has separate policy and value networks,

## Page 6

Neural Computing and Applications (2022) 34:1801–1814

combining them into a single network. Also, AlphaGo Zero
does not use supervised training on a human dataset, only
learning from self-play. The third algorithm that was
developed, AlphaZero [20], is a version of AlphaGo Zero
suitable for other games than Go. It no longer makes use of
any Go-specific game features. Further, the neural network
training is now done asynchronously, in parallel with the
game generation. Recently, a fourth algorithm was proposed, MuZero [16], which employs a learned game model
within the MCTS simulation. In addition to the AlphaZero
lineage, another, very similar, algorithm has been developed in parallel: Expert Iteration (ExIt) [1]. This algorithm
is used to play a game called Hex. Initially, ExIt only
trained a policy network. This network was trained similarly to AlphaGo Zero. Experiments with an additional
value head were also performed. The value estimates,
however, were not generated from games with full searches
performed in every move. Instead, the value target was
retrieved from playing games purely based on the prior
policy of the policy network. The output of the policy
network is used in the MCTS in a slightly different manner
than is done by AlphaZero. The modified UCT formula
from ExIt is reproduced in Equation 7. Here, wp is a
parameter to control the relative importance of the neural
network policy.
sﬃﬃﬃﬃﬃﬃﬃﬃﬃﬃﬃﬃﬃﬃﬃﬃ
log NðsÞ
UCTExIt ðs; aÞ ¼ Qðs; aÞ þ cuct
Nðs; aÞ
ð7Þ
pNN ðs; aÞ
þ wp
Nðs; aÞ þ 1

2.3 On-policy and off-policy learning
The difference between on-policy and off-policy algorithms is an important distinction in reinforcement learning, which makes it also worth considering when studying
AlphaZero-like algorithms. In reinforcement learning,
agents are acting in an environment following a certain
policy, the behavioural policy. Whilst doing this, the
algorithms learn about the values for a (possibly different)
target policy. If the behavioural policy and the target policy
are the same, the learning algorithm is called ‘‘on-policy’’,
if not, the algorithm is called ‘‘off-policy’’. On-policy
learning is the simplest and avoids many difficulties associated with off-policy learning, such as the ‘‘deadly triad’’,
where the combination of function approximation, offpolicy learning and bootstrapping can result in divergent
behaviour [22]. Despite this caveat, off-policy learning
may improve the learning process by decoupling exploration from the value estimate, and multiple successful
reinforcement learning algorithms have used it [10, 11].

1805

3 Value targets in AlphaZero
In this section, we start with explaining the notation of
AlphaZero self-play. After this, in Sect. 3.2, three value
targets from the literature are described. A new greedy
value target is proposed in Sect. 3.3. Finally, we show how
these targets are related to each other in Sect. 3.4

3.1 Policies, value functions and notation
In AlphaZero, two types of games are used during selfplay. First, there are the ‘‘real’’ games in which AlphaZero
plays against itself. All states encountered in these real
games are then used to train the neural network. Second,
there are the ‘‘simulated’’ games: for every move that
AlphaZero makes in a real game, it performs a Monte
Carlo Tree Search. This search consists of many simulated
games, from which the game tree is constructed. For every
node in this game tree, statistics are kept as explained in
Sect. 2.1. Both the real game as well as the simulated
games make use of a perfect model of the game. After
finishing a real game, we can traverse through both the real
game as well as through the game trees to find suitable value targets. We consider the following two policies
for traversing through these games and trees:
1. pMCTS ðs; sroot Þ: starting at state s, in the MCTS tree
which was created from root node sroot , this policy
selects the next action based on the normalized visit
counts of the children of node s. This is a policy that
traverses the game tree built of simulated games. We
leave out the a parameter in these policies, slightly
abusing our previously used notation for policies.
Leaving out this parameter indicates the function
returns a probability vector over all possible actions.
2. pAlphaZero ðsÞ: the AlphaZero move policy at a root state
s. This policy traverses the real game. Every move is
performed by running MCTS, and selecting actions
with probabilities proportional to the exponentiated
visit counts at the root node—which is influenced by
the Dirichlet noise and the temperature, as explained in
Sect. 2.2.2.
Both policies have to incorporate exploration. pMCTS
includes exploratory moves through exploration within
PUCT. In contrast, pAlphaZero needs to incorporate exploration to create diverse training data for the neural network,
and avoid overfitting. Both these policies have greedy
versions associated with them: pMCTS;greedy and
pAlphaZero;greedy , which select the action with the highest
visit count (in simulated and real games, respectively)
greedily. These are not directly used during the games of

123

## Page 7

1806

Neural Computing and Applications (2022) 34:1801–1814

self-play training, but for deployment in, e.g. a competition
pAlphaZero;greedy would be used.
Every node in a search tree has two estimated values
associated with it:
1. v^NN ðsÞ: The value of the represented state according to
the current neural network.
2. v^MCTS ðs; sroot Þ The value of the represented state
according to an MCTS search starting at root state sroot .
We consider games where the only reward the agent
receives is a terminal reward rðsterminal Þ ¼ 1 indicating
the win or loss of a game, or 0 for a tie. In addition, we
consider deterministic games. This allows us to use state
values within the MCTS rather than state-action values. In
our case, v^MCTS ðsroot ; sroot Þ becomes the average value from
all MCTS traces from sroot . Note that for any terminal state,
the values of v^MCTS ðsterminal ; sroot Þ and the final game outcome rðsterminal Þ are identical, as in such a terminal node the
true reward r is used rather than a NN estimation. At any
leaf node in the search tree with only a single visit,
v^MCTS ðsleaf ; Þ ¼ v^NN ðsleaf Þ. Let’s denote the multi-timestep state transition function with Kpn : S ! S, which uses
policy p to traverse either the simulated game tree or the
real game for n moves. n ¼ 1 indicates that the game tree
is traversed until a leaf node or a terminal node is reached.
Now, to relate all value targets to on-policy and offpolicy learning, consider the optimal value function, v ðsÞ.
The optimal value function is the maximum value function
over all policies [18]:
v ðsÞ ¼ max vp ðsÞ

behavioural policy is the policy that the agent follows
during self-play: pAlphaZero . The ideal target policy is the
target we wish to learn about: pAlphaZero;greedy . The actual
target policy is the policy that is being learned about
through the value targets. Getting this actual target policy
to be a close approximation of the ideal target policy, with
low bias1 and variance, is the goal for designing the value
targets. Actual target policies that have exploration incorporated within them result in biased value targets: suboptimal exploratory moves bias the value of all states
further on. Target policies that perform multiple steps using
pMCTS;greedy contain more variance. As every step taken in
pMCTS;greedy selects its action based on fewer MCTS visits
than the previous one, more uncertainty and thus variance
is added to the value target. A higher variance can limit the
learning speed of AlphaZero as more samples are needed to
get a reliable estimate.

3.2 Value targets from the literature
We can now describe the original AlphaZero and other
value targets y in the literature using the notation previously described. These value targets are also illustrated in
Fig. 1.
AlphaZero target In the original AlphaZero paper, the
value target for every state s is set to be equal to the final
game outcome of playing the game, following the nongreedy AlphaZero policy pAlphaZero . This results in the
following value target:

p

Ideally, AlphaZero would learn these optimal values and
their associated optimal policy. However, since this is
computationally not feasible, it is instead desirable to learn
about the policy that is used during final play:
pAlphaZero;greedy . We thus strive to learn about the target y
that is the expectation of the stochastic return GðsÞ ¼
PT1 t
t¼0 c rðst ; at Þ resulting from following the trajectory s
associated with the policy pAlphaZero;greedy . In this article, we
consider games of finite horizon where the only reward is
one associated with a terminal state, thus we maximise
undiscounted return (i.e., c ¼ 1) and can simplify this
expectation further:
y ¼ vpAlphaZero;greedy ðsÞ
¼ Es  pAlphaZero;greedy ½GðsÞ
h 
i
¼ Es r Kp1AlphaZero;greedy ðsÞ
Finally, to describe how the different value targets
approximate this value target, we introduce three kinds of
policies: the ideal target policy, the actual target policy and
the behavioural policy. As explained in Sect. 2.3, the

123

yAlphaZero ðsÞ ¼ v^MCTS ðsterminal ; sterminal Þ
¼ r ðsterminal Þ
where sterminal ¼ Kp1AlphaZero ðsÞ. This value target does not
bootstrap, uses single sample backups and has pAlphaZero as
its target policy, making it a form of on-policy learning2.
Due to the exploration in the target policy, this value target
is biased by exploratory moves.
Soft-Z target Instead of waiting for the final game outcome,
it is also possible to use the MCTS values of the root node
as a value target. We call this approach soft-Z, similar to
the naming used by Carlsson [6].
1

The bias that we talk about here is a different bias than the one
associated with the bias-variance trade-off between bootstrapping and
Monte Carlo methods. That bias is associated with the (transient)
effect of value initialization. The bias we are considering here is
permanent and associated with the difference between the actual and
ideal target policy.
2
The replay buffer that is used for training the neural network also
contains samples that were sampled from older versions of pAlphaZero .
One could argue that this makes AlphaZero off-policy, but we do not
go into the details about the effects of replay buffers in this work.

## Page 8

Neural Computing and Applications (2022) 34:1801–1814

1807

Fig. 1 The relationship between
the different value targets;
AlphaZero uses terminated
games, while greedy backups
target leaves of the tree (not
necessarily terminal)

ysoftZ ðsÞ ¼ v^MCTS ðs; sÞ
The MCTS value of a state converges to the true game
value as the number of simulations approaches infinity.
However, as AlphaZero is limited in the number of MCTS
simulations it can perform, this value target is also biased
by exploratory moves during the MCTS search. This value
target bootstraps in the simulated game tree, averages
multiple samples for a single backup (all simulations of the
MCTS search) and has the target policy pMCTS , making it a
form of off-policy learning.
A0C target. Moerland [12] has proposed to use a different value target in an AlphaZero variation for continuous action spaces. This target selects one child node of the
root greedily, and backs up the MCTS value of this child:


yA0C ðsÞ ¼ v^MCTS Kp1MCTS;greedy ðsÞ; s
This is again an off-policy value target. The target policy of
this target takes a single step using pMCTS;greedy and afterwards uses pMCTS . This target policy should be closer to
pAlphaZero;greedy , yet it still does not eliminate all exploration
due to the usage of pMCTS after the first step. This target
again bootstraps in the simulated game tree and averages
multiple samples for a single backup, yet over fewer
samples than soft-Z does.

3.3 A greedy value target
As previously mentioned, we desire to find a value target
which has a target policy that closely approximates
pAlphaZero;greedy , whilst following pAlphaZero as our behavioural policy. The previously described value targets all
fail in that they do not have a greedy target policy and are
therefore biased. The AlphaZero target incorporates
exploration from pAlphaZero . Soft-Z and A0C both incorporate exploration from pMCTS . We propose a new greedy
value target, resulting in AlphaZero with greedy backups:
A0GB. This target no longer incorporates any exploration
inside the target, allowing it to be valid for a greedy policy.
This value target is found by following the MCTS policy
greedily until a leaf- or terminal state is found. The value of
this state is then used as the value target:



yA0GB ðsÞ ¼ v^MCTS Kp1MCTS;greedy ðsÞ; s


¼ v^NN Kp1MCTS;greedy ðsÞ; s
This off-policy value target once again bootstraps, although
it does deeper backups than both soft-Z and A0C. It no
longer is able to average multiple samples since the node
from which the value is backed up only has a single MCTS
visit. This value target follows a greedy policy until
reaching either a terminal node or a leaf node, and therefore has a greedy target policy: pMCTS;greedy . Although this
policy is greedy, it is still only an approximation for
pAlphaZero;greedy . Descending the tree until a leaf node results
in an increasingly noisy policy as every subsequent node
has fewer MCTS visits than the previous one, whereas
pAlphaZero;greedy would perform a full MCTS search at every
subsequent node. This difference results in value targets
with higher variance.

3.4 Relationship between value targets
We now describe in more detail how the different value
targets relate to one another. We can construct a value target
based on three parameters, as illustrated in Fig. 2: two
parameters of bootstrapping and one parameter of backup
width. In contrast to many other forms of reinforcement
learning, where the agent moves through the environment in
one ‘‘direction’’, AlphaZero can move through the environment in two orthogonal directions: in the direction of the real
game of self-play, and in the direction of the simulated games
within the MCTS trees. This also means that we can bootstrap in these two directions. From here on, we consider
n-step bootstrapping in these two directions. It should be
noted that in the resulting family of value targets, the action
selection or the tree search itself are not modified. We only
change how the training targets for the value head of the
neural network are constructed once a full game of self-play
has been completed.
When dealing with real-game bootstrapping, the only
policy we can follow is pAlphaZero , as the states found
through following this policy are the only states that have
actually been visited. This also implies that if we are

123

## Page 9

1808

bootstrapping time-wise over a greater number of steps,
more exploration is incorporated in the value target.
Considering simulated-game bootstrapping, we can
follow any policy as long as this policy does not take us
outside of the search tree. One particularly interesting
policy to follow is pMCTS;greedy , as this policy is the policy
that is currently estimated to be the strongest. The more
steps that are taken in this direction however, the fewer
MCTS visits the states have received. This results in a
noisier policy and therefore could result in higher variance
for the value target.
The backup width is a measure for the amount of samples that support a value target. We can choose to backup
only the neural network value estimate, v^NN , or backup
v^MCTS , which is based on the whole subtree below this state
in the tree. v^MCTS thus also includes exploratory moves in
the value estimate. If the simulated bootstrapping is done
over more steps, these two values become more similar as
the node which is used to bootstrap from has fewer visits
and a smaller subtree below it. In the limit, at a leaf node,
these values are equal to one another: MCTS has only
visited this state once. One could also design value targets
that average values from multiple nodes in the tree, which
is another form of backing up values with a larger backup
width. In this article, we do not do this. Rather we only
look at algorithms that backup the value stored in a single
node, being either v^NN or v^MCTS .
We can write all previously described value targets in
the following manner:

123

Neural Computing and Applications (2022) 34:1801–1814



sim
ðsroot Þ; sroot
ytarget ðsÞ ¼ v^MCTS KpnMCTS;greedy

ð8Þ

real
sroot ¼ KpnAlphaZero
ðsÞ

Where nsim and nreal are the amount of steps to bootstrap in
the simulated and the real game respectively. How all four
value targets outlined above are described by this unified
notation can be seen in Table 1. An implementation of
these value targets is shown in Algorithm 2.
As previously mentioned, a desirable value target has a
target policy that approximates pAlphaZero;greedy closely with
low bias and variance. Target policies that incorporate
exploration within them result in biased value targets. The
amount of exploration incorporated in the value target is
dependent on the backup-width and the real-game backup
depth. The variance is dependent on all three dimensions:
increasing the real-game backup depth results in an
increased variance, as the method becomes closer to a
Monte Carlo method than a TD method. Similarly,
increasing the simulated-game backup depth also increases
the variance. Reducing the backup-width results in larger
variance as well. These effects result in the soft-Z, A0C
and A0GB being viable options in the bias-variance tradeoff. Whereas soft-Z has the highest bias, it also has the
lowest variance. A0GB has the lowest bias, yet it also has
the highest variance. A0C sits in between these two targets
on both measures. The AlphaZero value target has both a
high variance as well as a high bias, making this value
target sub-optimal in both aspects. This value target,
however, is on-policy and thus avoids the deadly triad.

## Page 10

Neural Computing and Applications (2022) 34:1801–1814

1809

Fig. 3 The gridworld domain on which a tabular version of
AlphaZero is demonstrated

Fig. 2 The three dimensions in which a value target can vary. The
area beyond the red-dashed line (from Soft-Z to A0GB) cannot be
reached as going deeper in the simulated-game tree results in fewer
visits of backup target and therefore directly results in a narrower
backup

Table 1 Relationship within the family of value targets in the unified
notation as described by Eq. 8
nsim

nreal

Width

AlphaZero

0

1

Single sample

soft-Z

0

0

Multi sample

A0C

1

0

Multi sample

A0GB

1

0

Single sample

4 Experiments and results
In order to expose the differences between the various
value targets, we first present results from a simple tabular
domain in Sect. 4.1. In this domain the optimal strategy is
trivial, and the learned values are easy to analyze. Subsequently, in Sect. 4.2, we present evaluations in the two
board games Connect-Four and Breakthrough as examples
of complex sequential interactions in large state spaces,
which require function approximation. Finally, we investigate similarities and differences in the effect of learning
targets on value and policy convergence between tabular
learning and deep learning in Sect. 4.3.

4.1 A tabular domain
In this section, we show the behaviour of the different
value targets in a small tabular domain. First, we describe
the domain and tabular AlphaZero modifications, then we
present and interpret the results.

Domain description The example Markov decision
process depicted in Fig. 3 illustrates a problem where
significant exploration, with on average poor returns, is
needed to be able to reach a final positive reward. This
domain has similarities to the Deep Exploration domain
[13], bsuite’s Deep Sea Exploration [14] and cliff-walking
[22]. It is a single-player environment, where the agent has
to move around in a grid. In every turn the agent can
choose between moving up, right or down. The terminal
states are the coloured blocks with a number in it, which is
the reward the agent receives for reaching that state. It is
obvious that the optimal policy would be to always move to
the right in every state. We use this domain to illustrate the
issues of the different backup variants.
Tabular AlphaZero modifications & experiment setup
The tabular version of AlphaZero no longer uses a
neural network for function approximation. Instead, it uses
policy and value tables with exponential moving average
filters, using fixed learning rates of 0.1 for the policy
table and 0.025 for the value table. The value table is
initialized with a value of 0 for every state. The policy
table is initialized with equal probabilities for every action.
Exploration and search hyperparameters set to the same
values as for the domains with function approximation that
will be introduced in the next section. cUCT , fdir and s are
set to 2.5, 0.25 and 1.0 respectively. The gridworld domain
is set up with length L ¼ 8 and each agent is trained for 40
000 games of self-play.
Results The resulting value estimates and the corresponding probability of moving right for the previously
described experiment can be seen in Figs. 4 and 5
respectively. During training, state 7 has been visited 14,
43, 106 and 540 times in total for the AlphaZero, soft-Z,
A0C and A0GB value targets respectively. The A0GB
value target results in the policy with the highest probability of moving to the right for every state and is the only
policy that selects moving to the right when doing a greedy
action selection, for all states. Also, this value target results
in the highest value estimates for every state.

123

## Page 11

1810

Neural Computing and Applications (2022) 34:1801–1814

Fig. 4 Value estimates in the gridworld domain, after 40 000 games
of self-play with 100 MCTS simulations per move

Fig. 5 Color indicates policy probability of moving right after 40 000
games of self-play with 100 MCTS simulations per move. Arrows
indicate the greedily selected action according to the tabular policy

(a) Connect-Four

(b) Breakthrough

commonly used for research on MCTS [3, 17] and they
require much less computational power to perform experiments on than for example Chess or Go.
Hyperparameter selection & experiment setup The large
number of hyperparameters of AlphaZero and our computational resources limit the possibility of doing extensive
hyperparameter optimization. As our research is strongly
dependent on the amount of exploration within pMCTS and
pAlphaZero , three hyperparameters are identified to be most
influential: cUCT , fdir and s. Their values are selected by
individually varying them on Connect-Four for the original
AlphaZero value target. cUCT , fdir and s are set to 2.5, 0.25
and 1.0 respectively. They are kept constant amongst all
different value targets and both games. 500 games of selfplay are performed each neural network iteration, and 100
MCTS simulations were executed per move during training. Three experiments were performed. As we are interested in both the performance of the trained NN by itself,
as well as the performance of the full greedy AlphaZero
including MCTS, we dedicate the first two experiments to
this. The first experiment compares the training performance of the different value targets on Connect-Four.
Here, we evaluate the performance of a greedy neural
network policy against a pure MCTS opponent with 200
simulations for 400 games every 10 network iterations. The
second experiment evaluates the training performance of
AlphaZero, including MCTS, using the different value
targets on Breakthrough. Since all AlphaZero variants very
quickly learn to significantly outperform our pure MCTS
baselines in Breakthrough, all AlphaZero variants were
tested against a baseline AlphaZero that was trained for 50
000 games instead. The final experiment is designed to
measure the sensitivity of the value targets to exploration.
Agents were trained for 25000 games on Connect-Four and
pitted against a pure MCTS opponent with 5000 simulations for 800 games with varying temperature coefficient s.
Results In Figs. 7 and 8, the training performance of
AlphaZero is shown for Connect-Four and Breakthrough
respectively. As expected, the performance of all

Fig. 6 Illustrations of the two board game domains on which
AlphaZero value targets are compared

4.2 Domains with function approximation
In this section, we show the behaviour of the different
value targets in two domains with function approximation.
The description of the domains and corresponding hyperparameters is followed by the results and their
interpretation.
Domain description: Connect-Four and Breakthrough
The value targets are tested on the two board games
Connect-Four and Breakthrough on a 6  6 board, illustrated in Fig. 6. These domains are selected as they are both

123

Fig. 7 Performance of the neural network, without MCTS, in
Connect-Four versus a pure MCTS opponent with 200 simulations

## Page 12

Neural Computing and Applications (2022) 34:1801–1814

1811

the temperature parameter than the original AlphaZero
value target.

4.3 Value and policy convergence in tabular vs.
deep learning

Fig. 8 Performance of AlphaZero, including MCTS, in 6x6 Breakthrough against an on-policy trained AlphaZero, trained for 50 000
games

Fig. 9 Performance of AlphaZero with 100 simulations after training
for 25000 games on Connect-Four for different values of the
temperature coefficient s during training. In the final evaluation, the
moves are selected greedily

AlphaZero agents increases over its training period, for
both Connect-Four as well as Breakthrough. In both games,
the agents trained with the original on-policy AlphaZero
value target learns significantly slower than the three
alternative value targets. In addition, the final performance
is worse. Interestingly, there is only a marginal difference
in performance between the three alternative value targets.
The results of the temperature sensitivity experiment can
be seen in Fig. 9. The A0GB value target is less sensitive to

In this subsection, we show additional experiments to help
explain the results we have seen in the previous sections. In
the toy domain, we saw a clear advantage of using the
A0GB value target. In the larger domains with function
approximation however, we saw the difference between the
Soft-Z, A0C and A0GB value targets diminish, even
though they still clearly outperformed the AlphaZero
baseline. Here, we perform the tests on game of Tic-TacToe, a game with a state-space size that allows us to use
both tabular as well as neural network based AlphaZero
approaches. In addition, as the game is easily solved, we
can compare value estimates and move selections done by
AlphaZero with the actual game-theoretic values of positions and moves. Three main hypotheses are tested. First,
we test the hypothesis that our A0GB value target results in
more accurate value estimates. Second, we test if the offpolicy value targets translate to improved move selection (a
stronger policy network) for any given state. Third, we
repeat the experiments that were performed for the larger
domains, and show how the trained agents’ win-rate is
influenced by the value targets. We show results for all
three experiments both with a tabular version of AlphaZero
as well as with an NN-based version of AlphaZero.
Convergence to correct value estimates. In Sect. 3.4, we
discussed the intuition that all value targets, with the
exception of A0GB, are biased estimators that do not
converge to the true values for a given state. Here, we test
this intuition by showing the mean absolute error between
the true value and the estimated values of states. We test on
a random selection of 250 states, kept the same across all
experiments. The results are shown in Fig. 10. We find that
for the tabular algorithm, A0GB most closely estimates the
state values. It should be noted though, that the mean error

Fig. 10 Mean Absolute Error
(MAE) of the value estimates on
Tic-Tac-Toe for a fixed
selection of 250 random states
compared to their true value.
The shaded area indicates the
standard deviation per run
calculated over 10 separate runs
of AlphaZero

123

## Page 13

1812

Neural Computing and Applications (2022) 34:1801–1814

Fig. 11 Non-greedy
performance of the policy head
of AlphaZero on Tic-Tac-Toe,
for a fixed selection of 250
random states. The value on the
y-axis indicates the mean sum
of the policy head/table of
correct moves for each state.
The shaded area indicates the
standard deviation calculated
over 10 separate runs of
AlphaZero

Fig. 12 Convergence of the
policy towards greedily
selecting a correct move on TicTac-Toe. Averaged over a fixed
random selection of 250 states.
The shaded area indicates the
standard deviation calculated
over 10 separate runs of
AlphaZero

Fig. 13 Win rates of AlphaZero against a selection of opponent
agents on Tic-Tac-Toe. The opponent agents were 500 snapshots of
partially trained agents, resulting in a total of 1 000 played games for
each evaluated agent. As most opponent snapshots already learned to

play optimally, the mean win rate reached is only slightly higher than
0.5. The shaded area indicates the standard deviation calculated over
10 separate runs of AlphaZero

of the value estimates remains high ( [ 0:55), after 50 000
games of self play. This could be explained by the fact that
our random selection of states includes many states that the
agent will barely or not at all visit during training, as they
require selecting a sequence of poor moves before reaching
these states. For the NN-based AlphaZero, which has been
trained for 10 000 games, A0GB and A0C achieve the
smallest errors. The mean error after training is also

significantly lower compared to their tabular counterparts
( 0:10). This could be indicative of the generalization
capabilities of the neural network.
Effect of value estimates on policy and win rates. For the
same random selection of states, we investigate the sum of
the policy outputs of correct actions for the neural network
and policy table. The results can be seen in Fig. 11.
Interestingly, the difference between Soft-Z, A0C and

123

## Page 14

Neural Computing and Applications (2022) 34:1801–1814

A0GB diminishes for the tabular AlphaZero, whereas there
were significant differences in their quality of value estimates. In the NN-based AlphaZero, the differences are
even smaller between all four value targets. The random
selection of states includes states that are far from the line
of optimal play. These states might not be visited at all
during training, preventing tabular AlphaZero from learning the correct policy in these states. When greedily evaluating the policy, the difference between all value targets
diminishes even further, as shown in Fig. 12. When agents
are evaluated against each other in a tournament setting, it
is found that the agents quickly reach a performance level
after a limited number of games (10 000 for tabular
AlphaZero, 1500 for neural network based AlphaZero) that
is not further improved upon. This could be caused by the
agents quickly learning the optimal moves for states close
to the greedy line-of-action, and all further training only
improving action selection for states that are not encountered during greedy tournament play. Differences in performance between all value targets are small. These results
are shown in Fig. 13.

5 Discussion and conclusions
In this work, we evaluated a number of different value
targets to use in an AlphaZero algorithm. The value target
used in the original AlphaZero algorithm incorporates
exploration within the value target, which results in bias.
Therefore, AlphaZero is unable to converge to an optimal
policy in some settings. In addition, this value target suffers
from high variance. We introduce a three-dimensional
space to describe a family of training targets that subsumes
the original AlphaZero training target, two other variants
from the literature and a novel greedy training target.
Our results show that within a small tabular domain, the
new greedy value target is the only target resulting in the
correct greedy action selection. This confirms the hypothesis that with a limited amount of MCTS simulations, all
three non-greedy value targets are unable to find the optimal policy, even after playing a large number of games in a
small environment. Even though this specific value target is
the only tested value target that is able to find the optimal
policy in the tabular domain, there is only little difference
in the performance of different value targets from this
family in the board games Connect-Four and Breakthrough, although they all performed significantly better
than the original AlphaZero value target. All three offpolicy value targets are trading off variance and bias in
different ways. It is possible that the amount of variance is
more important in the case of Connect-Four and Breakthrough, as the amount of computation and the limited size
of the neural network prevent AlphaZero from finding a

1813

policy close to the optimal one. An alternative explanation
would be that limited hyperparameter tuning is a key
limiting factor in that it brings the performance of the three
value targets closer together. In the smaller domain of TicTac-Toe, where both a tabular as well as a NN-based
AlphaZero is evaluated, using our greedy value target
significantly improves the quality of the value estimates in
both the value head of the neural network and tabular
representations. Surprisingly, this improved performance
of the value estimates does not significantly improve the
performance of the policy head of AlphaZero, in contrast to
both the results in the larger domains (Connect-Four and
Breakthrough) as well as in the toy domain.
Future research could further investigate the relationship
between value estimates and playing performance, possibly
on a larger variety of domains. This could shed light on our
results in Tic-Tac-Toe, and lead to techniques that better
utilize the higher quality value targets, translating them
into greater playing strength. Further work might also focus
on further exploration of the family of value targets (e.g.
such as TD(k) backups in the two dimensions shown in
Fig. 1), or on combining multiple value estimators. One
potential off-policy value target variant worth exploring
would traverse the real game until an exploratory move is
made, after which the simulated tree is followed greedily.
This removes exploration from real-game bootstrapping. It
is also an open question whether the winner’s curse applies
to A0GB (see discussion in Double Q-learning [8]).
Another route worth exploring would be to train the value
head on additional moves that exist in the game tree but are
not played in the real game, similar to the TreeStrap
algorithm that updates a heuristic function based on all
search node values for a minimax search [23]. This is now
possible as our proposed value target does not require a
final game outcome.
Acknowledgements The authors would like to thank the anonymous
reviewers for their constructive feedback, which helped improve the
manuscript. This work is part of the project Flexible Assets Bid Across
Markets (FABAM, project number TEUE117015), funded within the
Dutch Topsector Energie / TKI Urban Energy by Rijksdienst voor
Ondernemend Nederland (RvO).

Declarations
Conflicts of interest The authors declare that they have no conflict of
interest.

References
1. Anthony T, Tian Z, Barber D (2017) Thinking fast and slow with
deep learning and tree search. In: Advances in Neural Information Processing Systems, pp. 5360–5370
2. Auger D, Couetoux A, Teytaud O (2013) Continuous upper
confidence trees with polynomial exploration–consistency. In:

123

## Page 15

1814
Joint European Conference on Machine Learning and Knowledge
Discovery in Databases, pp. 194–209. Springer
3. Baier H, Winands MH (2014) Monte-carlo tree search and minimax hybrids with heuristic evaluation functions. In: Workshop
on Computer Games, pp. 45–63. Springer
4. Browne CB, Powley E, Whitehouse D, Lucas SM, Cowling PI,
Rohlfshagen P, Tavener S, Perez D, Samothrakis S, Colton S
(2012) A survey of monte carlo tree search methods. IEEE Trans
Comput Intell AI Games 4(1):1–43. https://doi.org/10.1109/
TCIAIG.2012.2186810
5. Campbell M, Hoane A, hsiung Hsu F (2002) Deep blue. Artif
Intell 134(1):57–83
6. Carlsson F, Öhman J (2019) Alphazero to alpha hero : A prestudy on additional tree sampling within self-play reinforcement
learning. Bachelor’s thesis, KTH, School of Electrical Engineering and Computer Science (EECS)
7. Coulom R (2006) Efficient selectivity and backup operators in
monte-carlo tree search. In: International conference on computers and games, pp. 72–83. Springer
8. Hasselt HV (2010) Double q-learning. In: Advances in neural
information processing systems, pp. 2613–2621
9. Kocsis L, Szepesvári C (2006) Bandit based monte-carlo planning. In: Fürnkranz J, Scheffer T, Spiliopoulou M (eds) Mach
Lear: ECML 2006. Springer, Berlin Heidelberg, pp 282–293
10. Lan L, Li W, Wei T, Wu I (2019) Multiple policy value monte
carlo tree search. CoRR arXiv:abs/1905.13521
11. Lillicrap TP, Hunt JJ, Pritzel A, Heess N, Erez T, Tassa Y, Silver
D, Wierstra D (2015) Continuous control with deep reinforcement learning. arXiv preprint arXiv:1509.02971
12. Moerland TM, Broekens J, Plaat A, Jonker CM (2018) A0c:
Alpha zero in continuous action space. arXiv preprint
arXiv:1805.09613
13. Osband I, Blundell C, Pritzel A, Van Roy B (2016) Deep
exploration via bootstrapped dqn. In: Advances in neural information processing systems, pp. 4026–4034
14. Osband I, Doron Y, Hessel M, Aslanides J, Sezener E, Saraiva A,
McKinney K, Lattimore T, Szepezvari C, Singh S, et al. (2019)
Behaviour suite for reinforcement learning. arXiv preprint
arXiv:1908.03568
15. Schaeffer J, Lake R, Lu P, Bryant M (1996) Chinook the world
man-machine checkers champion. AI Magazine 17(1):21
16. Schrittwieser J, Antonoglou I, Hubert T, Simonyan K, Sifre L,
Schmitt S, Guez A, Lockhart E, Hassabis D, Graepel T, et al.

123

Neural Computing and Applications (2022) 34:1801–1814
(2019) Mastering atari, go, chess and shogi by planning with a
learned model. arXiv preprint arXiv:1911.08265
17. Sharma S, Kobti Z, Goodwin S (2008) Knowledge generation for
improving simulations in uct for general game playing. In:
Wobcke W, Zhang M (eds) AI 2008: Advances in Artificial
Intelligence. Springer, Berlin Heidelberg, Berlin, Heidelberg,
pp 49–55
18. Silver D (2015) Ucl course on rl lecture 2: Markov decision
processes. https://www.davidsilver.uk/wp-content/uploads/2020/
03/MDP.pdf
19. Silver D, Huang A, Maddison CJ, Guez A, Sifre L, van den
Driessche G, Schrittwieser J, Antonoglou I, Panneershelvam V,
Lanctot M, Dieleman S, Grewe D, Nham J, Kalchbrenner N,
Sutskever I, Lillicrap T, Leach M, Kavukcuoglu K, Graepel T,
Hassabis D (2016) Mastering the game of Go with deep neural
networks and tree search. Nat 529(7587):484–489. https://doi.
org/10.1038/nature16961
20. Silver D, Hubert T, Schrittwieser J, Antonoglou I, Lai M, Guez
A, Lanctot M, Sifre L, Kumaran D, Graepel T, et al. (2017)
Mastering chess and shogi by self-play with a general reinforcement learning algorithm. arXiv preprint arXiv:1712.01815
21. Silver D, Schrittwieser J, Simonyan K, Antonoglou I, Huang A,
Guez A, Hubert T, Baker L, Lai M, Bolton A, Chen Y, Lillicrap
T, Hui F, Sifre L, van den Driessche G, Graepel T, Hassabis D
(2017) Mastering the game of go without human knowledge. Nat
550:354–359. https://doi.org/10.1038/nature24270
22. Sutton RS, Barto AG (2018) Introduction to Reinforcement
Learning, 2nd edn. MIT Press, Cambridge, MA, USA
23. Veness J, Silver D, Blair A, Uther W (2009) Bootstrapping from
game tree search. In: Y. Bengio, D. Schuurmans, J.D. Lafferty,
C.K.I. Williams, A. Culotta (eds.) Advances in Neural Information Processing Systems 22, pp. 1937–1945. Curran Associates,
Inc. http://papers.nips.cc/paper/3722-bootstrapping-from-gametree-search.pdf
24. Willemsen D, Baier H, Kaisers M (2020) Value targets in offpolicy AlphaZero: a new greedy backup. In: Adaptive and
Learning Agents (ALA) Workshop
Publisher’s Note Springer Nature remains neutral with regard to
jurisdictional claims in published maps and institutional affiliations.

