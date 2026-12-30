## Page 1

SAI
a Sensible Artificial Intelligence that plays with handicap
and targets high scores in 9×9 Go
F. Morandin, G. Amato, M. Fantozzi, R. Gini, C. Metta, M. Parton

arXiv:1905.10863v3 [cs.AI] 26 Nov 2019

Abstract
We develop a new model that can be applied to any perfect information two-player zero-sum game to target
a high score, and thus a perfect play. We integrate this model into the Monte Carlo tree search-policy
iteration learning pipeline introduced by Google DeepMind with AlphaGo. Training this model on 9×9
Go produces a superhuman Go player, thus proving that it is stable and robust. We show that this model
can be used to effectively play with both positional and score handicap, and to minimize suboptimal
moves. We develop a family of agents that can target high scores against any opponent, and recover
from very severe disadvantage against weak opponents. To the best of our knowledge, these are the first
effective achievements in this direction.

Contents
1 Introduction

2

2 The SAI framework
2.1 Modeling winrate as a sigmoid function of bonus points . . . . . . . . . . . . . . . . . . .
2.2 Duplicating the head of the neural network . . . . . . . . . . . . . . . . . . . . . . . . . .
2.3 Branching from intermediate position . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
2.4 Parametric family of value functions . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
2.5 Results from the 7×7 proof-of-concept . . . . . . . . . . . . . . . . . . . . . . . . . . . . .

3
3
4
4
4
4

3 Methods of this paper
3.1 Training a 9×9 SAI . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
3.2 Network structure . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
3.3 Scaling up complexity . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
3.4 Special issues . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
3.5 Elo evaluation . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
3.6 Training outcome . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
3.7 Score in a Go game . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
3.8 The experimental setting . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .

5
5
6
6
7
7
8
8
9

4 Results
4.1 SAI can play with handicap . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
4.2 SAI can target high scores . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
4.3 SAI can recover from very severe disadvantage . . . . . . . . . . . . . . . . . . . . . . . .
4.4 SAI can minimize suboptimal moves . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
4.5 SAI is superhuman . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
4.5.1 SAI has professional level . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
4.5.2 SAI won against a professional-level Go player with 6 additional malus points . . .

13
13
15
20
21
21
21
21

5 Developments
5.1 SAI and the game of Go . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
5.2 SAI and Deep Reinforcement Learning . . . . . . . . . . . . . . . . . . . . . . . . . . . . .

23
23
24

6 Conclusion

24

A Match between SAI and Hayashi Kozo 6P

26

1


## Page 2

B Match between SAI and Oh Chimin 7D

1

27

Introduction

The game of Go has been a landmark challenge for AI research since its very beginning. It seems both
very suited to AI, with the importance of patterns and the need for deep exploration, and very tough
to actually solve, with its whole-board features and subtle interdependencies of local situations. It is
no surprise that DeepMind first major effort and achievement was [16, AlphaGo], an AI that plays Go
at superhuman level. It is nevertheless quite surprising that the approach for this achievement works
even better without human knowledge [18, AlphaGo Zero] and that it is universal enough to be applied
successfully to Chess and Shogi [17, AlphaZero].
Despite the very specific application domain of Go, the AlphaGo family achieved several quite general
striking successes in Reinforcement Learning (RL). They incorporated Monte Carlo tree search into a generalized policy iteration scheme, for a better evaluation and improvement step, in this way obtaining more
realistic self-play games and thus a more stable learning process. They demonstrated that superhuman
performance in pure RL is possible, with minimal domain knowledge and no human guidance. AlphaZero
showed that this RL framework generalizes to several perfect information two-players zero-sum games,
suggesting that these techniques are stable in the more general setting of Multi-Agent RL – a still very
challenging framework suffering from non-stationarity and theoretical infeasibility.
As a demonstration of the widespread influence that the AlphaGo family is having on research,
PubMed gives 177 published papers citing the first AlphaGo paper from March 2016, and arXiv gives
191 preprint citing the December 2017 AlphaZero preprint, as of May 24th.
In perfect information two-players zero-sum games, maximizing the final score difference and the
related abilities of playing with positional or score handicap is still an open and important question. For
instance, it would allow any player to be ranked according to the score handicap needed to win 50% of
the times; it would allow human players to learn an optimal game ending, and more generally optimal
sequences of moves in every situation; it would allow human players to improve, by gradually decreasing
the handicap. AlphaGo is known to play suboptimal moves in the endgame, see for instance [19, moves
210 and 214, page 252], and in general many games in [19] not ending by resignation. This phenomenon
is rooted in the win/lose reward implemented in the Deep RL pipeline of AlphaGo. Score is unlikely to
be a successful reward, because a single point difference may change the winner, thus inducing instability
in the training. This has several downsides, see the detailed discussion in [15, Introduction].
Efforts in the direction of score maximization have been made in [1] and in [12]. However, these
attempts don’t use any of the modern DRL techniques, and thus their accuracy is quite low. The only
recent paper we are aware of is [22], where a Deep Convolutional Neural Network is used to predict the final
score and 41 different winrates, corresponding to 41 different scores handicap {−20, −19, . . . , 0, . . . , 19, 20}.
However, their results have not been validated against human professional-level players. Moreover, one
single self-play training game is used to train 41 winrates, which is not a robust approach. Finally,
in [21] the author introduces a heavily modified implementation of AlphaGo Zero, which includes score
estimation, among many innovative features. The value to be maximized is then a linear combination of
winrate and expectation of a nonlinear function of the score. This could be a promising approach.
In this paper we present a new framework, called Sensible Artificial Intelligence (SAI), that addresses
the above-mentioned issues through a novel modification of the AlphaGo framework: the winning probability is modeled as a 2-parameters sigmoid, function of the targeted score. Several self-play training
games are branched, reinforcing robustness of this model, see Section 2.3. We first introduced this framework in a previous work [15], where we conducted a proof-of-concept in the toy example of 7×7 Go. In
this paper we could exploit the 9×9 setting to prove that the results promised in the 7×7 proof-of-concept
have been indeed achieved, see the comment at the end of Section 2.5.
The implementation of the SAI framework [8] has been realized as a fork of Leela Zero [7], an open
source clean room implementation of AlphaGo Zero, by doubling the value-head of the neural network,
see Section 2. We performed two runs of the learning pipeline, from a random network to very strong
play on the 9×9 board, using two PCs with entry-level GPUs, see Section 3.
We then apply massive simulations to show that SAI is able to play Go with both positional and
score handicap, see Section 4.1, and can maximize the final score difference, see Section 4.2. Moreover,
SAI can leverage on its strength to recover from very severe disadvantage when playing against weaker
opponents, see Section 4.3. All these features have been validated against human players, see Section 4.5:
SAI won against a professional player and against a professional-level player with substantial handicap,
therefore showing superhuman strength and additional ability to win with handicap in games with humans.
Finally, human validation shows that SAI minimizes suboptimal moves when compared with Leela Zero,
see Section 4.4.

2


## Page 3

A final remark: AlphaGo-like software doesn’t play optimally when the winrate is very high or very
low, because in this case the winrate cannot distinguish optimal from suboptimal moves (see for instance
[19, moves 210 and 214, page 252], and in general many games in [19] not ending by resignation). Modeling
the winrate as a sigmoid makes it apparent that this is reminiscent of the “vanishing gradient” problem,
which SAI agents solve by moving focus on a non-vanishing area, see Section 2.4.

2

The SAI framework

This section quickly recalls the principles, definitions and notation introduced with more details in [15].

2.1

Modeling winrate as a sigmoid function of bonus points

In the AlphaGo family the winning probability (or expected winrate) of the current player depends on
the game state s. In our framework, we included an additional dependence on the number x of possible
bonus points for the current player: in this way, trying to win by n points is equivalent to play trying to
maximize the winrate in x = −n. We modeled the winrate with a two-parameters sigmoid function, as
follows:
1
σs (x) :=
1 + exp(−βs (αs + x))
The number αs is a shift parameter: since σs (−αs ) = 1/2, it represents the expected difference of
points on the board from the perspective of the current player. The number βs is a scale parameter:
the higher it is, the steeper is the sigmoid, the higher the confidence that αs is a good estimate of the
difference in points, irrespective of the future moves.
Since Go is an intrinsically uneven game in favor of the first player, which is traditionally black, a prespecified amount k of bonus points, called komi, is normally assigned to the white player at the beginning
of the game. For this reason, we incorporate the komi in the winrate function ρs (x) as follows:
ρs (x) := σs (x + ks ) =

1
1 + exp(−βs (αs + ks + x))

(1)

where ks denotes the signed komi, relative to the current player at s (i.e. ks = k if the current player is
white and ks = −k if the current player is black), and x is the additional number of bonus points with
respect to ks . The winning probability for the current player at position s with komi ks is then ρs (0), and
the predicted score difference from the perspective of the current player is αs + ks . Figure 1 illustrates
some examples.
Figure 1. Examples of modeling the winrate for the current player as a function of the additional
number of bonus points (that is, taking into account the ks = ±k komi points). On the upper left the
current player is winning, on the upper right the current player is losing. On the lower left the game is
uncertain, on the lower right the game is decided and score is likely to be close to 6.5 for the current
player.
1

Winrate for current player

Winrate for current player

1
.9

αs+ks= +6.5
βs= 0.4

.8
.7
.6
.5
.4
.3
.2
.1
0

αs+ks= -6.5
βs= 0.4

.8
.7
.6
.5
.4
.3
.2
.1
0

-20

-10 -9 -8 -7 -6 -5 -4 -3 -2 -1 0 1 2 3 4 5 6 7 8 9 10

Additional bonus points for current player

20

-20

-10 -9 -8 -7 -6 -5 -4 -3 -2 -1 0 1 2 3 4 5 6 7 8 9 10

20

-10 -9 -8 -7 -6 -5 -4 -3 -2 -1 0 1 2 3 4 5 6 7 8 9 10

20

Additional bonus points for current player

1

.9

Winrate for current player

1

Winrate for current player

.9

αs+ks= +6.5
βs= 0.2

.8
.7
.6
.5
.4
.3
.2
.1
0

.9

αs+ks= +6.5
βs= 5

.8
.7
.6
.5
.4
.3
.2
.1
0

-20

-10 -9 -8 -7 -6 -5 -4 -3 -2 -1 0 1 2 3 4 5 6 7 8 9 10

Additional bonus points for current player

20

-20

Additional bonus points for current player

For instance, in a position s of a game played with a komi of k, the winning probability of the current
player with 3 additional bonus points is ρs (3), and the winning probability of the current player with 4
additional malus points is ρs (−4).

3


## Page 4

2.2

Duplicating the head of the neural network

AlphaGo, AlphaGo Zero, AlphaZero and Leela Zero all share the same core structure, with neural networks
that for every state s provide:
• a probability distribution ps over the possible moves (the policy), trained as to choose the most
promising moves for searching the tree of subsequent positions;
• a real number vs ∈ [0, 1] (the value), trained to estimate the winning probability for the current
player.
In our framework, the neural network was modified to estimate, beyond the usual policy ps , the two
parameters αs and βs of the sigmoid, instead of vs . According to the choice introduced in Section 2.1,
the winning probability at the current komi ks is derived from αs and βs as ρs (0), where ρs is given by
(1). Note, however, that αs and βs are independent from ks .
In the rest of the paper, we denote the values estimated by the neural network by α̂s and β̂s , and the
corresponding estimated sigmoid given by inserting α̂s and β̂s in (1), by ρ̂s .

2.3

Branching from intermediate position

In order to train the two sigmoid parameters for each position, we relaxed the habit of starting all training
games from the initial empty board position, and sometimes branched games at a certain state s, changing
the komi of the branch according to the current estimate of αs . In this way, we generated fragments of
games with natural balanced situations but a wide range of komi values. This reinforces robustness of
the model. Only a sample of all the possible positions were branched, nevertheless the network was able
to generalize from this sample and obtain sharp estimates of αs , with high values of β̂s , for positions near
the end of the game.

2.4

Parametric family of value functions

In Leela Zero’s Monte Carlo tree search, every playout that reaches a state s then chooses among the
possible actions a (identified with children nodes) according to the policy ps (a) and to the evaluation
Q(s, a) of the winrate. The latter is the average of the value v(r) over the subtree of visited states r
rooted at a. The choice is done according to AlphaGo Zero UCT formula, see [18, 15].
In our framework, the value function equivalent to v(r) is the value ρr (0) of the sigmoid (1). We
designed an additional parametric family of value functions ν(r) = νλ,µ (r), λ ≥ µ ∈ [0, 1] computed as
(
R xλ
1
ρr (u)du λ > µ
νλ,µ (r) := xλ −xµ xµ
ρr (xλ )
λ=µ
with xλ and xµ pre-images via ρs of convex combinations between ρs (0) and 0.5, i.e.:
ρs (xη ) := η0.5 + (1 − η)ρs (0),

η = λ, µ

(2)

Here, xλ and xµ (and hence ν(r)) are computed according to the evaluation ρs at some earlier node s,
so that the integral means ν(r) entering in the averages Q(s, a) in order to be compared, are all done on
the same interval. Remark that x0 = 0 and x1 = −(αs + ks ). See Figure 2.
The aim of these value functions is to better deal with situations in which ρr (0) = ν0,0 (r) is close to 0
or to 1, when it is difficult to distinguish good moves from moves that do not change the winrate much,
but are bad for the score. The integral average we perform is useful to shift focus on a range of bonus
points for which the moves are easier to sort out.
We remark that for λ > 0 and µ ∈ [0, λ], νλ,µ (r) under-estimates or over-estimates the winning
probability, according to whether the player’s winrate is above or below 0.5. In the extreme scenario
λ = µ = 1, the agent ν1,1 would always believe to be in a perfectly balanced situation. Thus, it would
try to grab every single point, resulting in a greedy score-maximizing agent.
As we will show, when adopted, the parametric family νλ,µ is instrumental in pushing SAI towards
higher scores.

2.5

Results from the 7×7 proof-of-concept

In our previous work we showed that our framework can successfully be applied to 7×7 Go. In particular
we remark four achievements, obtained by the best networks of more than ten successful runs:

4


## Page 5

Winrate for current player

Figure 2. If s is a position and a a possible move, the value νλ,µ (a) is the average of the integrals of ρr
between xλ and xµ , where r are positions in a subtree rooted at a, and xλ and xµ determined according
to (2).

1
.9
.8

µ0.5+(1-µ)ρs(0)

.7
.6

λ0.5+(1-λ)ρs(0)

.5
.4
.3
.2
.1
0

xλ

xµ 0

Additional bonus points for current player
ρs where s is the current position

ρr where r is a position in the subtree rooted at move a from s

• The double value head estimated correctly both parameters in final and nearly final positions, with
α̂s + ks typically within 0.5 points from the real score difference and β̂s > 5. This is not trivial, since
the target to which the value head is trained is not a pair (α, β), but the boolean game outcome
at one single komi value, and in fact we couldn’t get this result without the branching mechanism,
which seems quite necessary to this end. This paper shows that this achievement was not due to
the relative small number of positions on 7×7 Go, see end of Section 3.7 and Figure 5.
• The sequences of moves chosen by the policy at the very beginning of each game correspond to what
is believed to be the perfect play (there are tentative solutions of 7×7 Go by strong professional
players, see [3, 23]). Moreover the estimated parameters for the initial position were α̂∅ ≈ 9 and
β̂∅ > 2, suggesting that the nets properly identified the fair komi of 9 points, and could win with
95% confidence if given just 0.5 bonus points from it. We believe that the play at 250 visits was
perfect or very near to perfect.
• The learning pipeline was efficient and fast, with high reproducibility between runs. In particular
500 millions nodes (equivalent to about 7 millions moves, or 250,000 games) were sufficient to go
from random networks to almost perfect play.
• The overall complexity of the games was high, with a clear understanding of subtle, non-local game
properties, such as seki and ko (at least at 250 visits), and this was achieved by nets with just 3
residual convolutional blocks. The performance did not improve by raising this value.
Finally we were able to test the use of the parameters of the value function and we proved that in a
winning position with score not yet set, larger values of λ increase the likelihood that the best move is
chosen.
However, 7×7 Go is never played at professional level, nor other artificial intelligences exist that we
could compare our nets to. Moreover, 7×7 games are too simplistic and score differences are too limited
to experimenting properly with different agents. Finally, the fact that almost perfect play can actually
be learnt on 7×7 Go, made the possibility of generalization to larger sizes at least dubious.
In this work we exploited the setting of 9×9 Go. This allowed us to challenge our assumptions and
prove that our framework is effective.

3

Methods of this paper

3.1

Training a 9×9 SAI

We performed two runs of 9×9 SAI to verify that the learning pipeline would also work on this much
more complex framework.
The process we implemented is similar to what was done in Leela Zero [7], with a sequence of generations, each one with a single network doing self-play games, beginning with a random net. Differently

5


## Page 6

from Leela Zero, in our setting there is no gating, meaning that after a fixed number of games the generation ends and a newly trained net is automatically promoted, without testing that it wins against the
previous one. The number of self-play games per generation is important for efficiency, and after some
initial experiments with larger values, we confirmed that a number as small as 2,000 is enough to get a
fast and stable learning (with the possible exception of the first 3-4 generations).
Each training was performed on the self-play games data of a variable number of generations, ranging
from 4 to 20, inversely proportional to the speed of the changes in the nets from generation to generation,
so that in the training buffer there would not be contradictory information.
In each generation, the proportion of complete games to branches was 2:1. Complete games always
spanned several komi values, chosen in 21 Z with a distribution obtained by interpreting the sigmoid ρ̂∅ (of
the current net, for the empty board) as a cumulative distribution function. Branches were originated from
random positions s (each position in a game or branch had the same probability p = 0.02 of originating
a new branch) and new komi set equal to ±α̂s (rounded to half an integer) with the sign appropriate for
the color of the current player, so that the starting position s with the new komi would be estimated as
fair for the two players.
The training hyperparameters changed several times during the two runs, with typical training rate
0.0001, batch size 512 and 4,000–10,000 training steps per generation. In the second run we experimented
with a kind of “weak gating”, in the sense that for every generation during the training we exported 10
networks, at regular intervals of steps, and then match every one against the previous network, finally
promoting the one with the best performance. It is unclear if this choice improves learning, but it seems
to reduce strength oscillations.

3.2

Network structure

The structure of the neural networks was always the same during the runs, though with different sizes.
Its main part is the same as Leela Zero. The differences from Leela Zero are: the value head, that in SAI
is a double head; the layer root of the value head, which is bigger; and some domain knowledge, added
to increase the network awareness of non-local properties of the position. In the following we give the
details of SAI network structure.
The input is formed by 17 bitplanes of size 9×9: one is constant, with 1 in all intersections (useful
for the network to be aware of borders, thanks to the zero-padding of subsequent convolutions). The
remaining planes hold 4 different features for the last 4 positions in the game: current player stones,
opponent stones, illegal moves, last liberties of groups. The latter two are peculiar Go features that were
not originally contemplated in Leela Zero, but their introduction can be very beneficial (see also [21]).
We remark that there is no need to code the current player color, as the evaluations should be valid for
all komi values: in fact we confirmed in [15] that this choice enhances somewhat the performances of a
7×7 SAI run.
The first layer is a 3 × 3 convolutional layer with k filters, followed by batch normalization and ReLU.
Then there is a tower of n identical blocks, each one a 3 × 3 residual convolutional layer with k filters
followed by batch normalization and ReLU.
On top of that there are the two heads. The policy head is composed by a 1 × 1 convolutional layer
with 2 filters, batch normalization and ReLU, followed by a dense layer with 82 outputs, one per move,
and then softmax.
The value head starts with a 1 × 1 convolutional layer with 3 or 2 filters (first and second run
respectively), batch normalization and ReLU, on top of which there are two almost identical sub-heads,
for α and β. Both sub-heads are composed by two dense layers. The first layer has 384 or 256 outputs
(for α or β sub-heads), and is followed by ReLU. The second layer has just 1 output. The β sub-head is
concluded by computing the exponential of the last output.
The loss function is the sum of three terms: an l2 regularization term, the cross-entropy loss between
the visits proportion and the network estimate of the policy, and the mean-squared error loss between
the game result and the winrate estimate ρ̂s (0).

3.3

Scaling up complexity

Since with limited computational resources the training of 9×9 SAI is very long, we decided to start the
process with simplified settings, scaling up afterwards as the performance stalled.
This approach was introduced with success in Leela Zero, by increasing progressively the network size,
from n = 5 blocks and k = 64 filters to n = 40, k = 256.
In 7×7 SAI it was observed that one could also progressively increase the number v of visits, as very
small values are more efficient at the beginning, while very large values may be needed for getting to

6


## Page 7

optimal play in the end. In particular it was noticed that with low visits the progress could become stuck
with a wrong sequence of initial moves.
In the first run we started with n = 4, k = 128 and v = 100 and progressively increased visits to
a maximum value of v = 850. Then we started increasing the network size to a maximum of n = 8,
k = 160. In total there were 690 generations, equivalent to about 1.5 millions games, 70 million moves
and 25 billions nodes.
In the second run we tried to keep the network structure large and fixed at k = 256, n = 12 and scaled
only the visits, starting from a lower value of v = 25 and going up to v = 400 in 300 generations.

3.4

Special issues

The learning pipeline we implemented differs from Leela Zero in several other choices and minor optimizations.
• We had the choice to set the agent parameters λ and µ during self-plays. Though the effect is not
completely understood, it was apparent that too high a value of these parameters would compromise
performance, so we mostly set µ = 0 and λ = 0 or λ = 0.1.
• The initial 25 moves of each game (starting the count from the empty board position, in case of
a branched game) were chosen randomly, according to the number of visits, with temperature 1
(i.e. proportionally) or less than 1. If a randomly chosen move was considered a “blunder” (we
experimented with several definitions) the positions before the last blunder in the game were not
recorded for training (since the epilogue of the game could be wrong for those positions).
• It is believed that the general Leela Zero framework has a tendency, for the policy of the first moves,
to converge to some fixed sequence that may be quasi-optimal. To avoid this we increased the depth
of search in the initial position, by exploiting symmetries and keeping the visits both high (without
early stop) and diversified (in the second run we experimented with a 75% maximum visits for any
move). Moreover we used a temperature higher than 1 for evaluating the policy.

3.5

Elo evaluation

Every run of a project like Leela Zero or SAI yields hundreds of neural networks, of substantially growing
strength, but also with oscillations and “rock-paper-scissors” triples. It is then quite challenging to give
them absolute numerical scores to measure their performance.
The standard accepted metrics for human players is the Elo rating [5, Section 8.4], defined up to an
additive constant in such a way that the difference of the rating of two players is proportional to the
log-odds-ratio of the first one winning:


P (player 1 wins)
E1 − E2 := 400 log10
P (player 2 wins)
Unfortunately it is not clear if the Elo model is rich enough to account for all the results among networks.
In particular it is obviously not able to deal with rock-paper-scissors situations.
Nonetheless it is always possible to estimate an Elo rating difference between two networks by making
them play against each other. When this is limited to matches between newly promoted networks and
their predecessor, as in Leela Zero, the resulting estimates are believed to give an Elo rating inflation, in
particular in combination with gating.
Previously on 7×7 SAI, we adopted a multivariate evaluation by matching networks against a fixed
panel, see [15], but though highly informative, this approach lacks the universality and reproducibility
that are expected when dealing with the more widespread setting of 9×9 Go.
Hence for 9×9 SAI we reverted to the Elo rating, but to get better global estimates of the networks
strengths, following [20], we confronted every network against several others, of comparable ability, obtaining a graph of pairings with about 1,000 nodes and 13,000 edges. More specifically, every promoted
network was compared with those of the same run with generation differences ±1, ±2, ±3, ±6, ±8, ±12,
moreover one every four networks was compared with 16 networks of a panel (slowly-changing within
both runs) and one every three networks was compared with the corresponding generation of the other
run.
The matches parameters were komi 7.5 (komi 7 in the second run), λ = µ = 0, 225 visits, 30 or more
games.
To estimate the Elo ratings of the networks, we implemented the maximum likelihood estimator, in a
way similar to the classic Bayesian Elo Rating [2], but with a specialization for dealing with draws in the

7


## Page 8

game of Go. Let N be the set of players, s = (sj )j∈N a vector of ratings, let M be the set of matches.
Define the log-likelihood as
i
Xh
l(s) =
ai log pi (s) + bi log qi (s) + ci log ri (s)
i∈M

where ai , bi , ci are the number of wins, draws and losses in game i for the first player fi ∈ N against
the second player gi ∈ N , and pi , qi , ri are estimates of the probabilities of winning, tying and losing,
obtained by maximizing the term
ai log pi + bi log qi + ci log ri
under the constraints


pi + qi + ri = 1


1 · pi + 21 · qi + 0 · ri

= sfi − sgi
400 log10
0 · pi + 21 · qi + 1 · ri
Then, by maximizing l(s) as a function of s, one finds an MLE ŝ for the Elo ratings, that is a robust
generalization of [2] particularly good for the large number of match games that can be generated by
computer programs.

3.6

Training outcome

While the real strength of SAI is its ability to deal with different komi values, with handicap, and to
target high score margins – these are discussed in the next section – it is also important, during each run,
to check the bare playing strength progress.
Figure 3 shows the Elo rating of the networks of both runs, anchored to 0 for the random network. It is
apparent that the growth is very fast at the beginning, ranging from random play to a good amateur-level
playing strength, and that Elo rating is less able to express the subtle differences in the playing style and
game awareness of more mature networks, where rock-paper-scissors situations are more frequent, and
where, for example, an exotic choice of the first moves by a network may balance a lesser understanding
of subsequent game situations.
The first run seems to oscillate rather widely, with occasional large drops in performance that anyway
disappear almost immediately. This may be due to the complete absence of gating. Long-time oscillations
after generation 400 seem mainly due to changes in the first moves preferences. The complexity of the
games seemed to increase steadily during both runs.
The second run was slightly more problematic, as some progress was lost around generation 200,
possibly because we upgraded the program during the run and had to adapt some parameters. The local
oscillations were smaller and the progress slightly slower in the first generations. The very last networks
performance seems inflated, possibly because recent networks are mainly matched against weaker ones.
Another valuable byproduct of the two runs is that we got an estimate of the bonus points for the
second player that makes the perfect game a tie, that is, fair komi. There are speculations on this subject
in the Go community and a general agreement that, with Chinese scoring, a komi of 7.5 should be quite
balanced.
Figure 4 shows that SAI believes that the fair komi should be 7 points. This is confirmed by both
runs, despite the fact that the final networks of the two runs have different preferences for the first moves:
in the first run 4-4, 6-6, 5-6, 6-5; in the second run 5-5, 3-2, then variable. These sequences evolved slowly
along the runs and the small oscillations in the fair komi estimate correspond to the times when these
moves preferences changed.

3.7

Score in a Go game

The final score of a Go game is a surprisingly delicate construct. The Japanese and Chinese scoring
methods are intrinsically difficult to implement in an algorithm: when two human players agree that the
game is finished, they both pass and the score is then decided by manually attributing stones and areas
of the board. The Tromp-Taylor scoring method on the other hand can be implemented quite efficiently,
and is in principle equivalent to the Chinese one, in the sense that an unfinished game position is winning1
for Black under Chinese scoring if and only if it is winning for Black under Tromp-Taylor scoring.
In fact, under Chinese rules, it is always possible to continue a finished game, without changing the
score, to a point when no more moves can be played by either player without losing points, and at that
1 Here we are referring to the concept of winning position for abstract perfect information two-players zero-sum games, not
to some condition on the expected winrate.

8


## Page 9

Figure 3. Estimate of the Elo rating as function of the generation for the two runs of 9×9 SAI. The
nets S1, S2, S3, W 1, W 2, W 3 are described in Section 3.8.

6000
W1

W2

S3

W3

5000

S1
S2

Value of Elo

4000
3000
2000
1000
0
0

100

200

300

400
Generation
Run 1

500

600

700

Run 2

point the Tromp-Taylor score is equal to the Chinese score. Basically, a game of Go is finished when both
players agree on how such a procedure would end.
For this reason Tromp-Taylor scoring was implemented in Leela Zero and in SAI, and by that, mature
networks learnt to estimate the winrate and, in the case of SAI, also the expected score difference, which
is the parameter α with appropriate sign and modified by komi.
To avoid long final phases, the program resigns, when the winrate estimate drops below a predefined
threshold, and in fact self-play games usually end by resignation of the losing side: pass is chosen very
rarely, because ending the game by double pass would trigger Tromp-Taylor scoring that is typically not
correct. When a game is decided by resignation, scoring is undefined, when it is decided by double pass,
there is no guarantee that Tromp-Taylor score is already equal to the Chinese one. As a consequence,
scoring is not a native feature in Leela Zero or SAI.
For our experiments we needed a precise evaluation of the score of a finished game, even if it ended
by resignation at a fairly early position. But it is difficult to implement an algorithm to compute exactly
the score of such a game, as it would in practice require to conduct the game up to the point when
Tromp-Taylor scoring can be applied, and this leads to a painstakingly long final part, after the winner
is already decided.
In this work we exploited the features of SAI itself to estimate score. The first choice could have been
to have a standard strong SAI network compute α̂s on the position s when the loser resigns. However
we realized after some experiments that this estimate is fairly unstable, in particular when β̂s is low,
and decided to make it more precise, by aggregating information from a large sample of positions in the
subtree of visited nodes rooted at s. This is the same principle introduced by AlphaGo Zero to assess
the winrate, but instead of the average, we chose the median, which proved to be stable when based on
1,000 visits. The algorithm was validated by an expert player on a set of 20 games. Figure 5 shows an
example.

3.8

The experimental setting

In order to conduct our experiments, we selected a set of strong and a set of progressively weaker nets.
We split the around 1,000 nets of SAI (see Figure 3) in 20 quintiles of Elo. We randomly chose 3 nets,
S1, S2 and S3, in the highest quintile stratified by time in the training, in order to obtain strong nets
qualitatively different from each other. We then randomly chose one net in each of the following strata:
14th, 8th, and 4th, and denoted them by W 1 (the strongest), W 2, and W 3 (the weakest). According to
a qualitative assessment, W 3 is stronger than a strong amateur, but is not at professional level.
To calibrate the nets, we had each of the strong nets play against itself and against all the weak nets
100 times, half times with black and half times with white, with komi 7.5 and with 1,000 visits.
The result is shown in Figure 6. As expected, each net won against itself around half of the times,

9


## Page 10

although it would win more often with white, consistently with the assessment that komi 7.5 is unbalanced
in favor of White (see Section 3.6). The proportion of victories against the weak nets progressed as
expected, with W 3 losing almost, but not all, of the games against all three strong nets.
Since the results on 100 games showed a little too much variability, in the next experiments we played
400 games for each setting, in order to reduce the uncertainty by half. The number of visits was kept to
1,000. The code of the experiment, as well as the files of the games in Smart Game Format, is available
at the link [9], and the datasets containing the results underlying the figures is available at the link [10].

10


## Page 11

Value of α at empty board

Figure 4. Evolution of the estimates α̂∅ and β̂∅ of the initial empty board position for the two runs
of 9×9 SAI. The value of α̂∅ , above, should be interpreted as an estimate of the fair komi, that is, the
bonus points for the second player that make the perfect game a tie. The value of β̂∅ , below, increases
indicating that the sigmoid corresponding to the initial position is becoming slowly steeper.

10
9
8
7
6
5
4
3
2
1
0
-1
-2
-3
0

100

200

300
400
Generation

500

Run 1

Run 2

600

700

600

700

Value of β at empty board

.6
.5
.4
.3
.2
.1
0
0

100

200

300
400
Generation
Run 1

11

500

Run 2


## Page 12

Figure 5. Estimate of the score at a position s when Black resigned in a standard 7.5 points komi game.
The black sigmoid is the estimate of ρs made by a strong net: based on this, the score from the point
of view of Black would be −1.97, with a 90% confidence interval of [−5.96; −2.01]. The gray sigmoids
are the estimates of ρr in positions of a subtree rooted on s and generated by the same strong net with
1,000 visits. The final estimate of the score of the game is the median of such α̂r ’s. In this example, the
estimate of the score from the point of view of Black is −2.59, which is very close to −2.5, the true score
of the game, according to the expert evaluation of a strong player.

1
.9

B

C

D

E

F

G

H

J

9

9

8

8

7

7

6

6

5

5

4

4

3

3

36

2

Winrate for current player

.8
A

2

1
B

C

D

E

F

G

H

score
after
evaluation:
-2.59

.6
.5
.4
.3
.2

1
A

score
before
evaluation:
-1.97

.7

J

.1
0

-20

-10 -9 -8 -7 -6 -5 -4 -3 -2 -1 0 1 2 3 4 5 6 7 8 9 10

20

Additional bonus points for current player

Figure 6. Calibration of the 3 strong nets versus themselves and each of the 3 weak nets.

N of victories of strong SAIs in 100 games

S1

S2

S3

100
90
80
70
60
50
40
30
20
10
0

Itself

W1

W2

W3

Itself

W1

As white

12

W2

As black

W3

Itself

W1

W2

W3


## Page 13

4

Results

4.1

SAI can play with handicap

We expected that, thanks to the knowledge of the sigmoid based on the experience of branching, SAI was
able to play with handicap, at least to a reasonable extent. To prove this we conducted two experiments.
In the first experiment, we had each of the strong nets play against itself and against all the weak
nets, half times with black and half times with white, with an increasing score handicap, that is, with
an increasing level of komi. The result is shown in Figure 7, where the score handicap is represented in
relative terms with respect to an even game of 7.5, i.e. “2” means 5.5 if the strong net is white, and 9.5
if the strong net is black.
Figure 7. Games of the 3 strong nets versus themselves and each of the 3 weak nets, with score
handicap increasingly disadvantageous for the strong net (in relative terms with respect to komi 7.5). In
the table, the percentages of victories are averages across the strong nets. The standard deviations (SD)
are computed between the averages of the three nets.

S1

S2

S3

100

% of victories of strong SAIs

90
80
70
60
50
40
30
20
10
0

0 2 4 6 8

0 2 4 6 8

0 2 4 6 8

0 2 4 6 8

0 2 4 6 8

0 2 4 6 8

0 2 4 6 8

0 2 4 6 8

0 2 4 6 8

0 2 4 6 8

0 2 4 6 8

0 2 4 6 8

Itself

W1

W2

W3

Itself

W1

W2

W3

Itself

W1

W2

W3

As white

Malus
0
0
0
2
2
2
4
4
4
6
6
6
8
8
8

Color
Black
White
Total
Black
White
Total
Black
White
Total
Black
White
Total
Black
White
Total

Itself
22.7 (SD: 11.7)
75.3 (SD: 5.8)
49.0 (SD: 4.6)
7.2 (SD: 5.3)
38.5 (SD: 3.0)
22.8 (SD: 1.5)
1.8 (SD: 1.9)
27.5 (SD: 4.3)
14.7 (SD: 1.2)
0.0 (SD: 0.0)
12.3 (SD: 16.0)
6.2 (SD: 8.0)
1.0 (SD: 0.9)
3.5 (SD: 4.4)
2.3 (SD: 1.8)

As black

Opponent
W1
W2
54.0 (SD: 5.3)
91.3 (SD: 7.0)
90.0 (SD: 5.3)
71.3 (SD: 11.0)
72.0 (SD: 1.0)
81.3 (SD: 9.0)
34.5 (SD: 25.2) 84.7 (SD: 2.8)
70.5 (SD: 2.8)
83.3 (SD: 2.3)
52.5 (SD: 13.4) 84.0 (SD: 0.3)
1.5 (SD: 1.8)
61.7 (SD: 4.5)
45.7 (SD: 5.5)
85.8 (SD: 4.5)
23.6 (SD: 3.6)
73.8 (SD: 4.4)
1.7 (SD: 1.3)
29.5 (SD: 2.6)
15.0 (SD: 7.0)
71.7 (SD: 10.4)
8.3 (SD: 3.7)
50.6 (SD: 6.5)
0.5 (SD: 0.9)
7.0 (SD: 6.2)
3.7 (SD: 2.8)
4.2 (SD: 0.8)
2.1 (SD: 1.7)
5.6 (SD: 2.7)

W3
97.3 (SD: 1.2)
96.7 (SD: 1.2)
97.0 (SD: 1.0)
90.0 (SD: 4.4)
97.7 (SD: 1.5)
93.8 (SD: 2.3)
71.3 (SD: 0.8)
96.5 (SD: 1.0)
83.9 (SD: 0.9)
50.0 (SD: 4.0)
78.8 (SD: 12.5)
64.4 (SD: 5.5)
17.5 (SD: 15.4)
15.3 (SD: 9.9)
16.4 (SD: 3.7)

When playing against themselves and against W 1 as white, the strong nets were able to win a sensible
share of games with up to 6 points of score handicap, while as black their share of victories decreased to
less than 2% on average at 4 points. Against the two weaker nets, all the strong nets kept an average
share of victories higher than 70% with white, and a reasonably high share of victories with black (higher
than 29% on average), when playing with up to 6 points of malus. With 8 malus points, the strong nets
could still win an appreciable share of times (5.6% and 16.4%), with both colors.
In the second experiment, we pushed the handicap further, having the three strong nets play against
W 3 both with additional, more extreme, score handicap and with the positional concept of handicap:
traditionally, “one handicap” (H1) means having no komi (actually, 0.5, to avoid ties), “two handicaps”
(H2) means having white start the game but with two black stones placed on the board. To follow the
tradition, we had the three strong nets play only with white. H2 is considered to be prohibitive on a 9×9

13


## Page 14

board: to make it less so, in the experiment we countered it with bonus points in favor of white. The
result is shown in Figure 8.
Figure 8. Games of the 3 strong nets as white versus W 3, with various levels of handicap. On first row,
score handicap: H1 corresponds to komi 0.5. On second row, positional handicap: the starting board
contains 2 black stones and white plays first, and H2 corresponds to komi 0.5. Since the strong nets
play white, lower komi points (from left to right) mean higher handicap. In the table, the percentages of
victories are averages across the strong nets. The standard deviations (SD) are computed between the
averages of the three nets.

% of victories of strong SAIs playing white

S1 vs W3
score handicap

S2 vs W3
score handicap

S3 vs W3
score handicap

100

100

100

90

90

90

80

80

80

70

70

70

60

60

60

50

50

50

40

40

40

30

30

30

20

20

20

10

10

0

0
7.5

5.5

3.5

1.5

0.5 -0.5 -1.5

-3.5

-5.5

-7.5

10
0

-9.5

7.5

H1

fair

5.5

3.5

1.5

0.5 -0.5 -1.5

-3.5

-5.5

-7.5

-9.5

7.5

H1

fair

S1 vs W3
positional handicap

100

90

90

90

80

80

80

70

70

70

60

60

60

50

50

50

40

40

40

30

30

30

20

20

20

10

10

0
4.5

2.5

0.5

0.5 -0.5 -1.5

-3.5

-5.5

-7.5

-9.5

H1

10

0
6.5

1.5

S3 vs W3
positional handicap

100

8.5

3.5

S2 vs W3
positional handicap

100

10.5

5.5

fair

0
10.5

8.5

6.5

4.5

2.5

H2

0.5

10.5

H2

8.5

6.5

4.5

2.5

0.5

H2

Komi
Type of handicap
Score handicap

Malus
points
0
2
4
6
7
8
9
11
13
15
17

Positional handicap

Komi

%

7.5
5.5
3.5
1.5
0.5
-0.5
-1.5
-3.5
-5.5
-7.5
-9.5
10.5
8.5
6.5
4.5
2.5
0.5

96.7 (SD: 1.2)
97.7 (SD: 1.5)
96.5 (SD: 1.0)
78.8 (SD: 12.5)
53.0 (SD: 11.7)
15.3 (SD: 9.9)
10.5 (SD: 1.0)
2.8 (SD: 2.4)
1.2 (SD: 1.3)
0.2 (SD: 0.3)
0.0 (SD: 0.0)
48.5 (SD: 6.1)
29.0 (SD: 5.6)
5.7 (SD: 4.2)
0.0 (SD: 0.0)
0.0 (SD: 0.0)
0.2 (SD: 0.3)

The upper side of the figure integrates the results of the previous experiment, showing that H1 (0.5
komi) is a handicap that makes games between the strong nets and W 3 even.
As expected, H2 proved prohibitive, even though in one single game S2 was able to win. When H2
was played with 6.5 komi, in few cases strong nets were able to recover, and with 8.5 the setting was
challenging again for W 3. With 10.5 the game was again approximately even.

14


## Page 15

4.2

SAI can target high scores

SAI nets can play with different agents, according to which of the value functions introduced in Section 2.4
is used. We expected that SAI, when playing with agents with high parameters, due to the systematic
underestimation of the number of advantage points, would have targeted high scores. We also expected
that this would come at the price of reducing its winning probability, due to two composite effects: on
the one hand, when playing against a strong opponent, SAI would overlook more solid moves, towards
moves riskier but with a higher reward; on the other, when being in disadvantage, SAI would have the
agent provide a delusional overestimate of its chances of victory, therefore jeopardizing its choices.
To explore those effects, we had the 3 strong nets play against themselves and against the 3 weak nets
with a family of agents: λ equal to 0.5 or 1, and µ being in turn 0, 0.5λ, 0.75λ, and λ. The result is
shown in Figure 9.
As expected, the winning probability of the strong nets when playing against themselves and against
W 1 decreased rapidly with increasing λ, especially for high values of µ and when playing as black. As
expected, however, for white the average score when winning, which was around 10 points at baseline
with λ = µ = 0, showed a remarkable improvement, up to +7.6 points on average when playing against
itself with λ = 1 and µ = 0.5, and up to +9.5 points on average when playing against W 1 with λ = µ = 1.
The loss of strength against W 2 and W 3 was not so apparent, even for high values of λ and µ. In
particular when playing white against W 3, the strong nets experienced a very small loss of stregth. On the
other hand, the improvement in score was substantial. Against W 2, when playing black, from a baseline
20.2 the average improvement was up to +6.6 with (λ, µ) = (0.5, 0.375), and when playing white, from a
baseline 8.6 the average improvement was up to +14.1 points with λ = µ = 1. Against W 3, when playing
black, from a baseline 17.4 the average improvement was up to +12.3 with (λ, µ) = (0.5, 0.25), and when
playing white, from a baseline 7.5 the average improvement was up to +23.7 points with λ = µ = 1.
The potential of the family of value functions would be better exploited if the choice of the value
function was targeted to the situation in the game, for instance the winning probability and the strength
of the opponent. We applied a variable agent by having the strong nets play against themselves and
against W 3 using three agents ((0.5, 0), (1, 0) and (1, 0.5)) which were only activated if the winrate was
higher than a threshold of, in turn, 50% and 70%.
The result of the games between the strong nets and themselves is shown in Figure 10. The threshold
effectively eliminated or contained the loss in strength. With black the winning probability, which was
30.0% on average at baseline, was not affected or even increased for µ = 0 and had a lowest point of
26.8% with µ = 0.5. With white the baseline winning probability was 69.2% on average, especially driven
by S3, and only decresed below 60.0% on average for (λ, µ) = (1, 0.5) and threshold 50%. The gains in
score were maintained or increased with thresholds. With black, from a baseline of 11.1 on average, the
gain was +5.9 on average with (λ, µ) = (1, 0.5) and threshold 70%. With white, from a baseline of 8.9 on
average, the gains were higher with threshold 50%, up to +13.3 on average with (λ, µ) = (1, 0.5) (mostly
driven by S3, and with a decreased winning probability). With threshold 70% the gains were smaller but
still sustained, up to +8.2 on average with (λ, µ) = (1, 0.5).
The result of the games between strong nets and W 3 is shown in Figure 11. The baseline winning
rate had not been bothered by λ = 0.5, but was hampered with λ = 1 and both µ for black, and for
(λ, µ) = (1, 0.5) for white: both thresholds restored it to a level equal or slightly lower than the baseline.
From the baseline of 17.4 for black and 7.5 for white, the score peaked with threshold 50, up to +23.5 for
black and +28.7 for white, in both cases with (λ, µ) = (1, 0.5). Threshold 70 obtained consistently less
remarkable performances.

15


## Page 16

16

% of victories of strong SAIs

100
90
80
70
60
50
40
30
20
10
0

100
90
80
70
60
50
40
30
20
10
0

100
90
80
70
60
50
40
30
20
10

0
0

10.0
9.5

12.1
9.8

11.2
7.4

5.4

14.9

7.5

12.8

5.4

15.6

7.4

14.5

S3 vs Itself

12.9
11.9

S2 vs Itself

9.7

15.0

0.5 0.5 0.5 0.5
0 0.25 0.375 0.5

7.3

15.1

14.2
12.4

8.0

6.9

12.3
10.7

14.6

12.7

16.1
12.1

S1 vs Itself

1
0

5.7

16.4

12.4
12.2

14.1
12.2

17.0

17.0

12.6

1
1
0.5 0.75

16.2

15.9

17.3

1
1

16.6

14.2

15.7

11.5

18.5

14.1
11.5

12.8
12.3

15.3
14.6

12.9

18.6
17.4
14.9

S3 vs W1

8.7

13.9

S2 vs W1

14.5
11.8

0.5 0.5 0.5 0.5
0 0.25 0.375 0.5

10.4

18.5

11.1
10.6

12.1
11.1

1
0

17.6
13.3

15.7
10.8

13.9
11.8

18.8
14.4

11.8

19.1

16.6

1
1
0.5 0.75

14.8
13.1

7.6

17.4

14.6

20.3

1
1

9.8

19.0

18.5

18.5

0
0

11.4

17.8

7.3

23.8

7.0

19.0

19.0

28.5

14.5

24.2

12.7
10.7

25.9

13.3

24.2

17.8

25.3

18.1

28.8

S3 vs W2

16.5

29.2

S2 vs W2

14.9

25.8

S1 vs W2

0.5 0.5 0.5 0.5
0 0.25 0.375 0.5

13.6

22.4

9.9

27.6

11.7

22.0

26.4

1
0

18.0

23.3

11.0

26.4

11.1

23.9

23.4
23.2

22.2
21.4

18.1

1
1
0.5 0.75

24.2
21.9

17.9

24.9

20.7
16.1

24.5

Average score - as black
Average score - as white

% victories - as black
% victories - as white

1
1

24.0
23.2

26.1
25.1

18.8

26.4

Parameters (λ,µ) of the agent of the strong SAI

0
0

8.9

16.4

8.7
8.4

9.9
7.3

14.8
12.2

S1 vs W1

0
0

7.2

17.2

6.7

18.2

8.4

16.9

17.9

32.4

16.3

29.0

16.7

27.8
19.1

30.0

19.3

24.4

21.6

30.5

21.3

29.3

S3 vs W3

19.3

28.6

S2 vs W3

17.0

28.9

S1 vs W3

0.5 0.5 0.5 0.5
0 0.25 0.375 0.5

13.7

23.3

12.3

24.5

10.8

25.3

Figure 9. Games of the 3 strong nets versus themselves and each of the 3 weak nets, with agents
adopting different value functions parameterized by λ and µ. In each subfigure, the lower part shows the
winning probability of the strong net, the upper part shows the average final score of the games won by
the strong net.

1
0

17.6

28.0

16.1

25.6

16.0

28.3

33.7
32.2

26.3

32.1

25.5
24.2

1
1
0.5 0.75

29.3
26.7

28.9
26.3

31.1
28.6

1
1

31.7
30.0

31.9
28.4

29.9
25.7


## Page 17

17

White

0
0.5

Black

1

0
0.5

1

λ

Color

0
0
0.25
0.375
0.5
0
0.5
0.75
1
0
0
0.25
0.375
0.5
0
0.5
0.75
1

µ

%
30.0 (SD: 5.0)
22.5 (SD: 6.8)
15.3 (SD: 6.9)
12.5 (SD: 7.0)
10.3 (SD: 3.5)
11.5 (SD: 4.8)
0.5 (SD: 0.5)
0.3 (SD: 0.6)
0.5 (SD: 0.9)
69.2 (SD: 13.5)
61.8 (SD: 9.8)
61.7 (SD: 14.4)
56.5 (SD: 11.0)
55.0 (SD: 11.6)
57.3 (SD: 14.3)
50.8 (SD: 13.3)
52.0 (SD: 12.6)
43.8 (SD: 14.1)
8.9 (SD: 1.3)
+2.5 (SD: 3.1)
+3.5 (SD: 2.5)
+4.6 (SD: 1.6)
+5.2 (SD: 2.3)
+4.7 (SD: 2.2)
+7.6 (SD: 2.1)
+6.6 (SD: 1.2)
+6.6 (SD: 2.0)

Score
11.1 (SD: 1.1)
-0.9 (SD: 2.1)
-0.3 (SD: 4.0)
+0.1 (SD: 4.7)
-2.9 (SD: 1.5)
-0.4 (SD: 3.6)

Itself
%
50.0 (SD: 17.3)
51.5 (SD: 12.6)
40.3 (SD: 6.3)
30.5 (SD: 12.8)
26.2 (SD: 16.1)
36.2 (SD: 13.0)
8.5 (SD: 8.3)
3.7 (SD: 3.5)
3.7 (SD: 5.1)
90.2 (SD: 4.9)
88.0 (SD: 0.5)
84.3 (SD: 4.6)
82.8 (SD: 6.0)
78.0 (SD: 5.2)
85.0 (SD: 4.4)
68.7 (SD: 7.3)
59.7 (SD: 11.5)
52.5 (SD: 14.7)

%
93.2 (SD: 2.0)
93.5 (SD: 1.3)
86.2 (SD: 0.8)
81.8 (SD: 2.8)
80.3 (SD: 8.1)
85.2 (SD: 5.8)
68.0 (SD: 5.8)
65.5 (SD: 3.0)
62.3 (SD: 0.3)
70.5 (SD: 4.4)
65.8 (SD: 0.8)
63.3 (SD: 1.9)
60.3 (SD: 3.3)
56.8 (SD: 4.5)
57.2 (SD: 2.5)
55.3 (SD: 3.7)
52.7 (SD: 6.3)
52.5 (SD: 4.8)

Opponent
Score
10.7 (SD: 5.0)
+2.7 (SD: 1.0)
+4.3 (SD: 1.9)
+2.3 (SD: 2.2)
+4.3 (SD: 3.0)
+2.7 (SD: 1.7)
+3.0 (SD: 8.8)
+0.7 (SD: 3.8)
-6.6
9.2 (SD: 0.7)
+2.0 (SD: 0.5)
+2.8 (SD: 0.1)
+4.6 (SD: 0.6)
+5.6 (SD: 0.6)
+5.1 (SD: 1.6)
+6.4 (SD: 2.0)
+9.0 (SD: 2.0)
+9.5 (SD: 0.8)

W1

Score
20.2 (SD: 3.2)
+3.8 (SD: 0.8)
+6.2 (SD: 5.3)
+6.6 (SD: 1.1)
+6.1 (SD: 5.3)
+4.3 (SD: 1.5)
+3.1 (SD: 2.9)
+3.2 (SD: 4.2)
+5.0 (SD: 3.2)
8.6 (SD: 2.4)
+3.2 (SD: 1.3)
+6.8 (SD: 1.0)
+7.8 (SD: 1.4)
+5.5 (SD: 1.6)
+4.8 (SD: 1.6)
+10.0 (SD: 0.9)
+12.3 (SD: 1.6)
+14.1 (SD: 4.0)

W2

Table 1. Data represented in Figure 9, averaged across strong nets. Average score is only computed
when at least 5 games were won. The scores are averages of the baseline scores of the three strong nets
when λ = µ = 0, and average differences with respect to baseline otherwise. The standard deviations
(SD) are computed between the averages of the three nets.

%
97.2 (SD: 1.0)
95.5 (SD: 0.9)
90.7 (SD: 0.6)
85.3 (SD: 4.3)
79.0 (SD: 5.0)
89.7 (SD: 3.1)
70.2 (SD: 4.3)
63.5 (SD: 4.4)
60.2 (SD: 2.0)
97.2 (SD: 0.8)
96.8 (SD: 1.0)
94.5 (SD: 0.0)
93.8 (SD: 1.3)
90.8 (SD: 5.0)
96.5 (SD: 0.5)
85.2 (SD: 1.9)
85.0 (SD: 2.6)
80.8 (SD: 3.2)

Score
17.4 (SD: 0.6)
+6.9 (SD: 1.3)
+12.3 (SD: 2.5)
+11.9 (SD: 1.4)
+10.5 (SD: 3.7)
+9.8 (SD: 2.1)
+10.6 (SD: 2.1)
+10.1 (SD: 4.2)
+10.6 (SD: 2.0)
7.5 (SD: 0.8)
+4.8 (SD: 2.1)
+9.5 (SD: 1.2)
+11.8 (SD: 3.0)
+12.5 (SD: 1.7)
+9.1 (SD: 1.4)
+21.4 (SD: 1.7)
+23.0 (SD: 5.1)
+23.7 (SD: 1.9)

W3


## Page 18

Figure 10. Games of the 3 strong nets versus themselves, with agents adopting different value functions
parameterized by λ and µ, when the pointwise estimate of victory is above a pre-defined threshold of 0%,
50% and 70%. In each subfigure, the lower part shows the winning probability of the strong net with
variable agent, the upper part shows the average final score of the games won by the strong net. In the
table, the percentages of victories are averages across the strong nets, and the scores are averages of the
baseline scores of the three strong nets when λ = µ = 0, and average differences with respect to baseline
otherwise. Average score is only computed when at least 5 games were won. The standard deviations
(SD) are computed between the averages of the three nets.

S1 vs Itself

S2 vs Itself

S3 vs Itself
25.6

23.2
21.4

% of victories of strong SAIs

18.6
16.2
11.2

12.7

14.1
12.2

12.6
9.5

7.4

19.5

18.5
14.6

16.0

17.3

18.3
16.5

15.8

11.0

12.1
9.8

8.8

12.3
10.7

18.3
16.6

13.4

17.5

18.4

18.4
14.9

15.9

21.2

21.2

20.8

18.9
17.3

18.7
16.4

15.1

12.4
12.2

11.4

10.0
9.5

17.0

16.2

12.9

7.3

6.9

18.8

12.5
10.6

11.2

5.7

100
90
80
70
60
50
40
30
20
10
0

0
0
0

0.5 0.5 0.5
0 0 0
0 50 70

1
0
0

1 1
0 0
50 70

1 1 1
0.5 0.5 0.5
0 50 70

0
0
0

0.5 0.5 0.5
0 0 0
0 50 70

1
0
0

1 1
0 0
50 70

1 1 1
0.5 0.5 0.5
0 50 70

0
0
0

0.5 0.5 0.5
0 0 0
0 50 70

1
0
0

1 1
0 0
50 70

Parameters (λ,µ) of the agent of the strong SAI and threshold for agent activation
% victories - as black

Average score - as black

% victories - as white

Average score - as white

Opponent
Itself

Color

λ

µ

Threshold

Black

0
0.5

0
0

1

0

0
0
50
70
0
50
70
0
50
70
0
0
50
70
0
50
70
0
50
70

0.5

White

0
0.5

0
0

1

0

0.5

%
30.0 (SD: 5.0)
22.5 (SD: 6.8)
31.7 (SD: 6.8)
27.5 (SD: 7.8)
11.5 (SD: 4.8)
29.3 (SD: 8.1)
32.0 (SD: 12.8)
0.8 (SD: 0.4)
26.8 (SD: 9.0)
28.7 (SD: 12.7)
69.2 (SD: 13.5)
61.8 (SD: 9.8)
64.2 (SD: 9.8)
66.2 (SD: 11.3)
57.3 (SD: 14.3)
60.8 (SD: 8.1)
64.3 (SD: 7.5)
50.8 (SD: 13.3)
52.5 (SD: 8.2)
60.0 (SD: 8.3)

18

Score
11.1 (SD: 1.1)
-0.9 (SD: 2.1)
+3.4 (SD: 3.4)
+4.1 (SD: 1.1)
-0.4 (SD: 3.6)
+4.5 (SD: 3.4)
+3.4 (SD: 1.2)
+4.1 (SD: 2.6)
+5.9 (SD: 1.1)
8.9 (SD: 1.3)
+2.5 (SD: 3.1)
+8.5 (SD: 3.2)
+7.3 (SD: 4.7)
+4.7 (SD: 2.2)
+9.9 (SD: 3.1)
+6.4 (SD: 4.3)
+7.6 (SD: 2.1)
+13.3 (SD: 2.5)
+8.2 (SD: 4.1)

1 1 1
0.5 0.5 0.5
0 50 70


## Page 19

Figure 11. Games of the 3 strong nets versus W 3, with agents adopting different value functions
parameterized by λ and µ, when the pointwise estimate of victory is above a pre-defined threshold of 0%,
50% and 70%. In each subfigure, the lower part shows the winning probability of the strong net with
variable agent, the upper part shows the average final score of the games won by the strong net. In the
table, the percentages of victories are averages across the strong nets, and the scores are averages of the
baseline scores of the three strong nets when λ = µ = 0, and average differences with respect to baseline
otherwise. The standard deviations (SD) are computed between the averages of the three nets.

S1 vs W3

S2 vs W3

S3 vs W3
43.3

42.2
38.1
35.4

34.3
32.1
27.5

28.3

31.1

30.8

28.6

28.3

27.3

% of victories of strong SAIs

25.6

18.2

17.5

16.0

17.5

24.4

26.8

38.3
33.4

29.3

16.1

17.4

18.1

17.6

0.5 0.5 0.5
0 0 0
0 50 70

1
0
0

26.7

25.7

23.3

17.2

21.8

13.7

12.3

10.8
8.4

37.4

36.0

28.0

26.9

26.3
21.5

21.2

18.1
14.7

28.9

28.6

24.5
22.7

34.7

34.2
31.6

30.2

25.3

16.9

41.0

40.3
39.7

7.2

6.7

100
90
80
70
60
50
40
30
20
10
0

0
0
0

0.5 0.5 0.5
0 0 0
0 50 70

1
0
0

1 1
0 0
50 70

1 1 1
0.5 0.5 0.5
0 50 70

0
0
0

0.5 0.5 0.5
0 0 0
0 50 70

1
0
0

1 1
0 0
50 70

1 1 1
0.5 0.5 0.5
0 50 70

0
0
0

1 1
0 0
50 70

Parameters (λ,µ) of the agent of the strong SAI and threshold for agent activation
% victories - as black

Average score - as black

% victories - as white

Average score - as white

Color

λ

µ

Threshold

Black

0
0.5

0
0

1

0

0
0
50
70
0
50
70
0
50
70
0
0
50
70
0
50
70
0
50
70

0.5

White

0
0.5

0
0

1

0

0.5

Opponent
W3
%
Score
97.2 (SD: 1.0) 17.4 (SD: 0.6)
95.5 (SD: 0.9) +6.9 (SD: 1.3)
96.3 (SD: 2.5) +9.8 (SD: 0.7)
96.2 (SD: 1.6) +10.5 (SD: 0.9)
89.7 (SD: 3.1) +9.8 (SD: 2.1)
96.2 (SD: 0.3) +17.3 (SD: 0.1)
96.7 (SD: 0.8) +15.6 (SD: 0.6)
70.2 (SD: 4.3) +10.6 (SD: 2.1)
91.3 (SD: 0.8) +23.5 (SD: 1.9)
89.3 (SD: 0.6) +23.1 (SD: 2.8)
97.2 (SD: 0.8) 7.5 (SD: 0.8)
96.8 (SD: 1.0) +4.8 (SD: 2.1)
97.7 (SD: 1.0) +10.2 (SD: 0.5)
96.8 (SD: 1.3) +9.3 (SD: 2.6)
96.5 (SD: 0.5) +9.1 (SD: 1.4)
95.5 (SD: 1.3) +16.0 (SD: 2.4)
95.8 (SD: 1.4) +13.8 (SD: 1.4)
85.2 (SD: 1.9) +21.4 (SD: 1.7)
90.7 (SD: 2.3) +28.7 (SD: 5.7)
89.5 (SD: 4.2) +23.3 (SD: 2.1)

19

1 1 1
0.5 0.5 0.5
0 50 70


## Page 20

4.3

SAI can recover from very severe disadvantage

As demonstrated in Section 4.1, SAI can play with handicap, and strong nets maintain a remarkably
high winning probability even when they play with substantial disadvantage. Victory becomes rare in H1
and H1 with additional malus points; or H2 with 6 or even 8 bonus points. In such severe situations we
investigated whether having the strong net overestimate its advantage would help it keeping a solid game
until the weak net made some error, allowing the strong net to leverage on its own superiority and win.
To this aim we had the 3 strong nets play with W 3 in the four severe disadvantageous situations, with λ
set to 0.5 and to 1. The result is shown in Figure 12.
Figure 12. Games of the 3 strong nets versus the weakest net, playing white with handicap incremented
or decreased. Since the strong nets play white, lower komi points mean higher disadvantage. Type of
handicap 1: score handicap. Type of handicap 2: positional handicap (the starting board contains 2
black stones and white plays first). In the table, the percentages of victories are averages across the
strong nets. The standard deviations (SD) are computed between the averages of the three nets.

S1 vs W3

S2 vs W3

S3 vs W3

100

90

80

70

60

50

40

30

20

10

0

1
0.5
0

1
0.5
0.5

1
0.5
1

1
1
1
-1.5 -1.5 -1.5
0
0.5
1

2
8.5
0

2
8.5
0.5

2
8.5
1

2
6.5
0

2
6.5
0.5

2
6.5
1

1
0.5
0

1
0.5
0.5

1
0.5
1

1
1
1
-1.5 -1.5 -1.5
0
0.5
1

2
8.5
0

2
8.5
0.5

2
8.5
1

2
6.5
0

2
6.5
0.5

2
6.5
1

1
0.5
0

1
0.5
0.5

1
0.5
1

1
1
1
-1.5 -1.5 -1.5
0
0.5
1

2
8.5
0

2
8.5
0.5

2
8.5
1

2
6.5
0

2
6.5
0.5

2
6.5
1

Type of handicap, komi, λ

Type of
handicap
Score

Komi

λ

%

0.5

0
0.5
1
0
0.5
1
0
0.5
1
0
0.5
1

53.0 (SD: 11.7)
57.3 (SD: 5.6)
44.8 (SD: 6.5)
10.5 (SD: 1.0)
11.6 (SD: 1.0)
6.7 (SD: 0.3)
29.0 (SD: 5.6)
29.0 (SD: 8.8)
19.3 (SD: 1.2)
5.7 (SD: 4.2)
14.8 (SD: 6.7)
11.2 (SD: 2.4)

-1.5

Positional

8.5

6.5

With λ = 0, both S1 and S3 had won less than 5% of the times with 2 handicaps and a bonus of
6 points (komi 6.5). In both cases, setting λ to 0.5 increased substantially the winning probability, to
12.0% and 22.5% respectively. In the case of S2, that had had a better performance than S1 and S3
in this extreme situation, increasing λ to 0.5 didn’t have any noticeable effect. Setting λ to 1 did not
further improve the winning probability for any of the strong nets. In the other, less extreme situations of
disadvantage, the effect of setting λ to 0.5 was inconsistent, while further increasing λ to 1 never improved
the winning probability.

20


## Page 21

4.4

SAI can minimize suboptimal moves

As mentioned in the Introduction, AlphaGo playing suboptimal moves and winning often by a small
margin is common knowledge among Go players, based on professional analysis of public AlphaGo games
against humans[19]. In order to quantify this claim and, at the same time, prove that SAI acts less
suboptimally, in July 2019 the following experiment was organised. Since AlphaGo and AlphaGo Zero
are not publicly available, we selected a recent, very strong Leela Zero (LZ) net.2 We ran 200 games
between LZ and W3, the weakest net in our experiments. LZ was assigned white and won all the games.
We drew a 10% random sample from the 200 games. Our strongest net, S1, had won 194 times out of
200 games played as white against W3, with (λ, µ) = (1, 0) (see Section 4.2). We drew a random sample
of 20 games from the 194. We shuffled the 40 games and labeled them with an anonymous identifier.
We asked two strong amateur players (4D and 3D) to score the 40 games and to identify whether
the winner had played suboptimal moves. We also asked them to rate their own estimate of score as
‘reliable’ or ‘non reliable’. The two assessors did not communicate with each other during assessment.
As a result, the scores of 32 games were rated ‘reliable’ by both assessors. The average difference in score
between the two assessors was 1.53, in detail 0.8 among ‘reliable’ and 4.3 among ‘non reliable’ games.
We computed the mean of the two scores and we linked the data to the identity of the winners: LZ or
SAI. We found that the average scores of LZ and SAI were, respectively, 6.3 and 16.0 (single-tail t-test:
p < 0.001), or 6.0 and 15.0 when restricting to ‘reliable’ games (single-tail t-test: p = 0.006). The games
with no suboptimal moves were 18 (90%) for SAI and 11 (55%) for LZ (χ2 test: p = 0.013). The files of
the games in Smart Game Format, the manual assessment and analysis are available at this link [11]. In
summary, even though LZ won more games, it got signficantly lower scores, and made significantly more
suboptimal moves, with respect to SAI playing with an agent targeting high scores.

4.5

SAI is superhuman

4.5.1

SAI has professional level

A match was scheduled on May 2019 between SAI and Hayashi Kozo 6P, a professional Japanese player.
The match was composed by 3 games, at alternate colors, and komi 7.5. The first to play black was to
be chosen randomly. SAI was set to play with net S1, 50, 000 visits, λ = µ = 0, two threads, and resign
threshold set at 5%.
Game 1. SAI (Black) vs Hayashi Kozo 6P (White) Due to the komi, White started with a lead,
that SAI quantifies as approximately 62% of winning probability. White managed to keep his
advantage till move 18 where he played at H2, a regular move for a strong human player. However,
following this move, SAI’s evaluation of its own chances rose immediately to 86%. The next sequence
led to an easy win for Black, and we suspect that after move 27 SAI’s choices started to be suboptimal
(these games were played with λ = µ = 0, see Section 5). The game is represented in Appendix A,
Figure 15. A closer look into SAI’s calculation revealed a sequence starting at move 18 (E4 E5 D6
H2 H7 G6 F8 G8 H1 J2 G7 H8 F7 E8 E6 G4 J5 H3 J3 J4 D8 F9 J3) that would have led White
to win, consistently with his initial advantage. This sequence, represented in Figure 13, is truly
extraordinary and an expert Go player judged it as superhuman.
Game 2: Hayashi Kozo 6P (Black) vs SAI (White) The game was decided at an early stage by
move 7, F6, which was judged by SAI as a mistake with respect to move G5. SAI managed this
initial lead without giving Black any chance to recover. Eventually White won by 6.5 points. The
game is represented in Appendix A, Figure 16.
Game 3: SAI (Black) vs Hayashi Kozo 6P (White) Game 3 was perfectly balanced until move 16,
when White played B4. This move led to the forcing sequence C5 C4 C2 B2 E3 E4 that guaranteed
life to the black group at the bottom, as well as the initiative. After that Black played C7, leaving
to White no choice but to resign. The game is represented in Appendix A, Figure 17. Instead of
B4, SAI would have recommended another superhuman sequence, C7 C6 E3 D2 B4 B5 H2 G2 J3
C2 B2 J2 J1 B1 C4 G1 J4 H6 E1 A4 B3 E5 E4 H5 D1 C1 A2 G5 A1 F5, that would have led white
to win the capturing race against the black group at the bottom. This sequence is represented in
Figure 14.

4.5.2

SAI won against a professional-level Go player with 6 additional malus points

A match was scheduled on May 2019 between SAI and Oh Chimin 7D, a 7-Dan Korean amateur player
whose strength is estimated by the official Go rating system of the European Go Federation GoR [6] at
2 See https://github.com/leela-zero/leela-zero/issues/863#issuecomment-497599672.

21


## Page 22

Figure 13. The sequence that would have led White to win in Game 1 between SAI and Hayashi Kozo
6P.

A

B

C

D

E

F

G

H

J

9

9

14 7 8 12
13 11 5
3 15
6
2
17
1
16
18 19
4 10
9

8
7
6
5
4
3
2
1
A

B

C

D

E

F

G

H

8
7
6
5
4
3
2
1

J

2,752 points, equivalent to professional players: for instance Fan Hui 2P, the Chinese professional who
contributed to the development of AlphaGo, has GoR 2,771.
The first game was set to be an even game, that is, komi 7.5; SAI was scheduled to play white. The
sequence was scheduled to run for 5 games; whenever SAI would won, the next game would be again with
same colors, and additional 2 malus points for SAI; whenever Oh Chimin 7D would won, the next game
would be with the same level of malus points for SAI, and exchanged colors. SAI was set to play with
net S1, 50, 000 visits, λ = µ = 0, two threads, and resign threshold set at 5%.
The result of the match is summarized in Table 2. SAI won the first 3 games playing white. The
fourth game was won by Oh Chimin 7D, playing black with 6 additional bonus points, that is, komi was
7.5 − 6 = 1.5. As scheduled, in the next game SAI played with black and the komi was set with same
level of disadvantage: since SAI was black, it was set to 7.5 + 6 = 13.5. This game was won by SAI.
Table 2. Result of the games of the match between SAI and Oh Chimin 7D, with increasing handicap
for SAI.

Game

1
2
3
4
5

Color
of
SAI
W
W
W
W
B

Komi

7.5
5.5
3.5
1.5
13.5

Malus
of
SAI
0
2
4
6
6

Result

Winner

W+2.5
W+R
W+R
B+R
B+1.5

SAI
SAI
SAI
OC
SAI

Game 1. Oh Chimin 7D (Black) vs SAI (White) No significant mistake by Black could be noticed, according to SAI evaluation. The game was won by White by 2.5 points. The game is
represented in Appendix B, Figure 18. Since we estimated the fair komi to be 7, we can say that
during the game Black progressively lost approximately 2 points. However, a thorough analysis
of SAI evaluations suggests that White started playing suboptimal (these games were played with
λ = µ = 0, see Section 5) moves starting from move number 20. This behaviour, similar to the one
observed in Game 1 against Hayashi Kozo 6P, was indirectly confirmed by the next games, where
SAI was able to win with up to 6 points of handicap.
Game 2: Oh Chimin 7D (Black) vs SAI (White) White started with 2 malus points, i.e. komi 5.5.
According to this initial disadvantage, SAI’s evaluation started below 50% and remained that way
up to move 11, when Black played G5, instead of the move B7 that SAI would have recommended.

22


## Page 23

Figure 14. The sequence that would have led White to win in Game 3 between SAI and Hayashi Kozo
6P.

A

B

C

D

E

F

G

H

J

9

9

8

8

1
2

7
6

7

6
22
4 20 5 15
23
3
21
3
2 27 11 10 4
1 29 14 26 25 19
5

A

B

C

D

E

F

18
28 24

6

17
9
8 7 12
16
13

4

G

H

5

3
2
1

J

At this stage the game was already decided in White’s favor. White maintained the lead till Black’s
resignation. SAI’s evaluation suggests that White was ahead of 4.5 points. The game is represented
in Appendix B, Figure 19.
Game 3 and 4: Oh Chimin 7D (Black) vs SAI (White) Game 3 and 4 were played with komi
respectively 3.5 and 1.5 (i.e. 4 and 6 bonus points for Black). When Black resigned at the end
of Game 3, he evaluated that he would have won with 2 more bonus points. Therefore, in the
next game, Black replicated up to move 15, when White diverged from the Game 3. SAI evaluated
its position slightly more disadvantageous in Game 4 compared to Game 3, where it suffered from
additional 2 malus points. At move 16, in Game 3 it preferred D2, while B4 was its choice in Game
4. This is a corroboration that SAI’s evaluations are komi-dependent. At move 16, SAI evaluated
that both games were in an unfavorable position. In Game 3, Black missed the winning sequence
at move 30 (the sequence C8 D1 H7 E1 F2 C1 C4 B5 B4 A4 J6 J3 B7 D5 A3 A5 C6 H1 D6 A2)
that would have led him to win the capturing race against White’s group, and eventually the game
by 1.5 points. In Game 4, Black did not missed the chance and maintained the lead throughout the
game (more than 50% of winning probability), eventually winning by resignation. The games are
represented in Appendix B, Figure 20 and Figure 21.
Game 5: SAI (Black) vs Oh Chimin 7D (White) This time SAI took Black and 6 malus points,
corresponding to a 13.5 komi. In the previous game the difference between SAI and Oh Chimin 7D
was around 4/6 points, therefore we expected a well balanced game. Indeed, White managed to
keep his initial lead until move 26 at H4. At this point, SAI evaluation of its own chances rose from
33.8% to 64.7%. This decided the game in Black’s favour: eventually Black won by 1.5 points. The
game is represented in Appendix B, Figure 22. SAI, instead, spotted the winning sequence (F7 E8
H6 H5 F8 H8 J6 F9 J3 J5 D5 E6 G9 F6 E7 G7 E9 D8 D6 G8 B1 F4 H4) that would have led White
to a 0.5 victory.
According to expert Go knowledge, winning against a professional-level player with 6 points of handicap on a 9×9 board is an achievement that classifies SAI as superhuman.

5

Developments

5.1

SAI and the game of Go

Many opportunities associated with SAI’s framework are still unexplored. For instance, the variable
agents introduced at the end of Section 4.2 may be used in dependance of other parameters with respect
to the pointwise estimate of the winrate, or used in conjunction with an estimate of the strength of the
opponent. Symmetrically, the ability of SAI to recover from very severe disadvantage against a weaker
opponent, that was highlighted in Section 4.3, may probably be better exploited if the agent were variable.

23


## Page 24

Indeed, it may be suggested that, as soon as a mistake from the weaker opponent re-opens the game, a
variable agent could restore its proper assessment of the winrate, thus switching its aim from recovering
points to targeting victory and improving effectively its chances.
Moreover, note that SAI is able to win with substantial handicap, even in situations when the information stored in the sigmoid is of little help because the winrate is very low. Similarly, a SAI net is able
to win when playing with λ = µ = 1, when the winrate is constantly close to 0.5, even when playing with
an equally strong opponent (itself). We speculate that both those this abilities amount to the quality of
the policy, that stems from experience gained during branched games. It would be interesting to test this
hypothesis.
In the games we organized with human players, see Section 4.5, our primary goal was victory. For this
reason we used λ = µ = 0. As a consequence, we observed that SAI made some suboptimal moves. A
promising development is using SAI with variable λ and µ against humans, for competitive and teaching
purposes, in order for it to choose optimal moves with humans even when it is winning.
All such opportunities will have a chance to be fully exploited when SAI is trained to play on the
19×19 board.

5.2

SAI and Deep Reinforcement Learning

After the seminal papers on Atari [14] and AlphaGo [16], Deep Reinforcement Learning (DRL) has been
a major research topic. The SAI framework, at its essence, is a variation into the high-level, domainindependent aspects of DRL, stemming from the assumption that probability of success is a function of
the targeted score, belonging to a parametric family of functions whose parameters can be learned by a
neural network. The only requirement for SAI to contribute to an application is that success is linked to
some score in the first place. This is true in many instances of zero-sum two-player games, for instance
Othello, where a Leela Zero approach has been advocated for but not yet pursued [13]. In fact, DRL was
recently used to address broader challenges, such as multi-player games, with incomplete information,
and/or with non-zero sum. Whenever score is relevant for success, SAI can contribute with parametric
modeling of winrate as a function of targeted score, with branching training techniques, with real-time
score estimates, with a parametric family of agents which allow real-time tuning the playing style to the
opponent and to the game circumstances. For instance Puerto Rico [4] could benefit from the generalpurpose aspects of SAI. Finally, DRL is expected to extend to other domains outside of games, spanning
from robotics to complex behaviors in 3D environments and character animation: as science progresses
by contamination, we would not be surprised if SAI could be part of this conversation, too.

6

Conclusion

In conclusion, we have demonstrated the achievements of our framework in the 9×9 setting. Expanding
to the 19×19 setting and experimenting with other games will allow to fully exploit the potential of SAI,
both in the context of domain-independent Deep Reinforcement Learning, and as a means to progress
towards the perfect Go game.

Acknowledgements. We thank Hayashi Kozo 6P and Oh Chimin 7D for accepting the challenge of
playing with SAI; Alessandro Martinelli 2D, Davide Minieri 3D and Alessandro Pace 4D for support in
the validation of suboptimal moves, and Michele Piccinno and Francesco Potortı̀ for technical support.

24


## Page 25

References
[1] Petr Baudiš. Balancing MCTS by Dynamically Adjusting the Komi Value. ICGA Journal, 34(3):131–
139, 2011.
[2] Rémy Coulom. Bayesian Elo rating, 2010. http://www.remi-coulom.fr/Bayesian-Elo/ [Online;
accessed 10-Nov-2019].
[3] James Davies. 7× 7 Go. American Go Journal, 29(3):11, 1995.
[4] Rafal Drezewski and Maciej Kleczar. Artificial Intelligence Techniques for the Puerto Rico Strategy
Game. volume 74, 06 2017.
[5] Arpad E. Elo. The Rating of Chessplayers, Past & Present. ISHI Press International, Bronx NY
10453, 2008.
[6] European Go Federation. European Go Database. http://www.europeangodatabase.eu/EGD/ [Online; accessed 19-May-2019].
[7] Gian-Carlo Pascutto and contributors. Leela Zero, 2018. http://zero.sjeng.org/home [Online;
accessed 17-August-2018].
[8] Gianluca Amato and contributors. SAI: a fork of Leela Zero with variable komi. https://github.
com/sai-dev/sai [Online; accessed 10-Nov-2019].
[9] Rosa Gini and contributors. Experiments with SAI 9 × 9, 2019. https://drive.google.com/file/
d/1vGMlc9VcjwOFxV1MxytbrrbgVOBSP4pA [Online; accessed 11-Nov-2019].
[10] Rosa Gini and contributors. Tables of results, 2019. https://drive.google.com/open?id=
1d07zfPxITgA6YQiT5smSXuvDrFdOe6pg [Online; accessed 11-Nov-2019].
[11] Rosa Gini and contributors. Validation of suboptimal moves in SAI and LZ games, 2019. https://
drive.google.com/open?id=1VARf2fLpJvurdXSGsV9z_mkqdk3kQzmM [Online; accessed 11-Nov-2019].
[12] Jilmer Justin. GoCNN - using CNN to do move prediction and board evaluation for the board game
Go. https://github.com/jmgilmer/GoCNN [Online; accessed 10-Nov-2019].
[13] Pawel Liskowski, Wojciech Jaskowski, and Krzysztof Krawiec. Learning to Play Othello With Deep
Neural Networks. IEEE Trans. Games, 10(4):354–364, 2018.
[14] Volodymyr Mnih, Koray Kavukcuoglu, David Silver, Andrei A. Rusu, Joel Veness, Marc G. Bellemare, Alex Graves, Martin Riedmiller, Andreas K. Fidjeland, Georg Ostrovski, Stig Petersen, Charles
Beattie, Amir Sadik, Ioannis Antonoglou, Helen King, Dharshan Kumaran, Daan Wierstra, Shane
Legg, and Demis Hassabis. Human-level control through deep reinforcement learning. Nature,
518(7540):529–533, February 2015.
[15] Francesco Morandin, Gianluca Amato, Rosa Gini, Carlo Metta, Maurizio Parton, and Gian-Carlo
Pascutto. SAI a Sensible Artificial Intelligence that plays Go. In International Joint Conference on
Neural Networks, IJCNN 2019 Budapest, Hungary, July 14-19, 2019, pages 1–8, 2019.
[16] David Silver, Aja Huang, Chris J Maddison, Arthur Guez, Laurent Sifre, George Van Den Driessche,
Julian Schrittwieser, Ioannis Antonoglou, Veda Panneershelvam, Marc Lanctot, et al. Mastering the
game of Go with deep neural networks and tree search. Nature, 529(7587):484, 2016.
[17] David Silver, Thomas Hubert, Julian Schrittwieser, Ioannis Antonoglou, Matthew Lai, Arthur Guez,
Marc Lanctot, Laurent Sifre, Dharshan Kumaran, Thore Graepel, et al. A general reinforcement
learning algorithm that masters chess, shogi, and Go through self-play. Science, 362(6419):1140–
1144, 2018.
[18] David Silver, Julian Schrittwieser, Karen Simonyan, Ioannis Antonoglou, Aja Huang, Arthur Guez,
Thomas Hubert, Lucas Baker, Matthew Lai, Adrian Bolton, et al. Mastering the game of Go without
human knowledge. Nature, 550(7676):354, 2017.
[19] Antti Törmänen. Invisible: the games of AlphaGo. Hebsacker Verlag, 2017.
[20] Seth Troisi. MiniGo Model Evaluation, 2019. https://cloudygo.com/all-eval-graphs [Online;
accessed 10-Nov-2019].
[21] David J Wu. Accelerating Self-Play Learning in Go. arXiv:1902.10565, 2019.
[22] Ti-Rong Wu, I Wu, Guan-Wun Chen, Ting-han Wei, Tung-Yi Lai, Hung-Chun Wu, Li-Cheng Lan,
et al. Multi-Labelled Value Networks for Computer Go. arXiv:1705.10701, 2017.
[23] Li Zhe. Qi lu qipan zui you jie [7x7 Weiqi Optimal Solution]. Weiqi tiandi [The World of Weiqi],
(20):11, 2015.

25


## Page 26

A

Match between SAI and Hayashi Kozo 6P

The SGF files of these games are available as supplementary data attached to this arXiv version of the
paper.
Figure 15. Game 1. SAI (Black) vs Hayashi Kozo 6P (White). Black wins by 1.5 points.
A

B

C

D

E

F

G

H

J

9

9

8

37 25 23

7

24 21 10

6

38 20

7

19

5

22

8

2

4

32 31 17 35
4

3

36

2

8

5
1
27

9
3

33 29

7

13 28

6

6

30

43 12

4

34 45 46 16

3

26 11 15 14 18

2

40 39 41 44 42

1

A

B

C

5

D

E

F

G

1

H

J

Figure 16. Game 2: Hayashi Kozo 6P (Black) vs SAI (White). White wins by 6.5 points.
A

B

C

D

E

F

G

H

J

9

9

8

30 14

6

4

34 26 31

7

32 13 10

5

3

8

2

8

25

6

45 12 11

7

7

9

27

5

33 29 15

1

6

5

4

44 28 35

43 41

4

3

20 21 23 42 40 19

3

2

36 22 24 16 18 17

2

1

38 37 39
A

B

C

D

E

F

G

1

H

J

46 at 13

Figure 17. Game 3: SAI (Black) vs Hayashi Kozo 6P (White). Black wins by resignation.
A

B

C

D

E

F

G

H

J

9

9

6

8

8

23

7

13
3

6

5

17

4

16 18

3

6

5

2

4

8

10

4

12 11 21 14

7

9

3

20 19

2

7

1

22

5

15

E

F

2

1

1

A

B

C

D

26

G

H

J


## Page 27

B

Match between SAI and Oh Chimin 7D

The SGF files of these games are available as supplementary data attached to this arXiv version of the
paper.
Figure 18. Game 1. Oh Chimin 7D (Black) vs SAI (White). Komi 7.5. White wins by 2.5 points.
A

B

C

D

E

9

15 43 42

8

11 10 25 12

7

32

F

G

H

J

26

9

38

8

7

7

4

2

8

16 37

5

31 51 40

3

9

6

49

5

35 48

4

34 17 33 27 47 23 20

4

3

36 24 14 30

21 13 29

3

2

46 22 18 19 45

2

1

44 28 50

1

A

B

1

C

D

6

E

39

41

F

6

5

G

H

J

Figure 19. Game 2. Oh Chimin 7D (Black) vs SAI (White). Komi 5.5. White wins by resignation.
A

B

C

D

E

F

G

H

J

29

9

9

8

26 23 22 27

9

7

8

7

28 21 16 17 3

8

6 13

7

6

20 19 25

38 37 39

6

5

10 24 1

2 11 18 41

5

4

14 15

12 42

4

40

3

32 31 5

3

2

4

34 33 30 35

2

36

1

A

B

1

C

D

E

F

G

H

J

Figure 20. Game 3. Oh Chimin 7D (Black) vs SAI (White). Komi 3.5. White wins by resignation.
A

B

C

D

41

E

F

G

H

J

54 56 55 58 49

9

8

31 28 29 40 53 48 47 44

8

7

35 19 30

18 32 43

7

6

37 34 38 57 24 22 21 45

6

9

3

5

36

2

1

25

5

20 33

5

27 50

4

4

62 39 51 52 23

3

15 14

6

8

4

11 46

3

2

17 13 16

7

59 10 12 26

2

1

42

60

1

A

B

C

D

E

F

61 at 55

27

9

G

H

J


## Page 28

Figure 21. Game 4. Oh Chimin 7D (Black) vs SAI (White). Komi 1.5. Black wins by resignation.
A

B

C

D

E

F

G

H

J

9

9

8

8

24

7

26

2

28 25 34

7

6

42 48 40 39 27 30 32 33 44

6

5

29 21 3

4

22 16 18 41

3

51 15 14

2

38

1

31 5

35 45

5

47

46

4

6

8

4

9

11 43

3

17 13 19

7

20 10 12 36

2

23 37 50

1

A

B

C

D

E

F

G

1

H

J

49 at 38

Figure 22. Game 5. SAI (Black) vs Oh Chimin 7D (white). Komi 13.5. Black wins by 1.5 points.
A

B

C

D

E

F

G

H

J

9

39 38 40

9

8

35 33 34

8

41 42

7

6

6

5

7

6

19

43

5

25 31 29

32

1

45 13 27 30

5

4

4

37 16

4

8

9

44

3

47 12 11

7

2

10 14 21 28

2

20 15 23 36 17 18

1

49 48 46 24 50
A

B

C

D

E

26

22

3

2

1

F

51 at 20

28

3

G

H

J
