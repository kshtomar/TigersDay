## Page 1

1

O LIVAW: Mastering Othello without Human
Knowledge, nor a Fortune

arXiv:2103.17228v4 [cs.LG] 4 Mar 2022

Antonio Norelli, Alessandro Panconesi
Dept. of Computer Science, Università La Sapienza, Rome, Italy

Abstract—We introduce O LIVAW, an AI Othello player adopting the design principles of the famous AlphaGo programs.
The main motivation behind O LIVAW was to attain exceptional
competence in a non-trivial board game at a tiny fraction of
the cost of its illustrious predecessors. In this paper, we show
how the AlphaGo Zero’s paradigm can be successfully applied
to the popular game of Othello using only commodity hardware
and free cloud services. While being simpler than Chess or Go,
Othello maintains a considerable search space and difficulty
in evaluating board positions. To achieve this result, O LIVAW
implements some improvements inspired by recent works to
accelerate the standard AlphaGo Zero learning process. The
main modification implies doubling the positions collected per
game during the training phase, by including also positions not
played but largely explored by the agent. We tested the strength
of O LIVAW in three different ways: by pitting it against Edax,
considered by many the strongest open-source Othello engine,
by playing anonymous games on the web platform OthelloQuest,
and finally in two in-person matches against top-notch human
players: a national champion and a former world champion.
Index Terms—Deep Learning, Computational Efficiency, Neural Networks, Monte Carlo methods, Board Games, Othello

I. I NTRODUCTION
NLY a year after AlphaGo’s landmark victory against
Go master Lee Sedol another sensational development
took place. An improved version of AlphaGo called AlphaGo
Zero asserted itself as the strongest Go player in the history
of the game [1]. The remarkable feature of AlphaGo Zero
was that, unlike its predecessor and unlike all previous game
software, it learned to master the game entirely by itself,
without any human knowledge. As subsequent follow-up work
quickly showed, AlphaGo’s paradigm– an interesting blend of
deep and reinforcement learning– seems to be general and
flexible enough to adapt to a wide array of games [2], [3].
These extraordinary successes came at a price however, and
quite literally so. The amount of computational and financial
resources that were required was so huge as to be out of
reach for most academic and non-academic institutions. Not
coincidentally these well-endowed projects and their followups took place within giant multinational corporations of the
IT sector [4], [5]. These companies deployed GPUs by the
thousands and hundreds of TPUs. A recent study looked
at the number of petaflops per day that were required to
train AlphaGo Zero and other recent well-known results in
AI [6]. The paper shows an exponential growth with a 3.4month doubling period. This is clearly unsustainable for most

O

Corresponding authour: Antonio Norelli (email: norelli@di.uniroma1.it).

academic labs and departments and even the greatest majority
of companies. Another aspect of the same problem is the
amount of training needed. AlphaGo Zero required 4.9 million
games played during self-play. And in order to attain the level
of grandmaster for games like Starcraft II and Dota 2 the
training required 200 years and more than 10, 000 years of
gameplay, respectively [7], [8].
Thus one of the major problems to emerge in the wake
of these breakthroughs is whether comparable results can be
attained at a much lower computational and financial cost
and with just commodity hardware. In this paper we take
a small step in this direction, by showing that AlphaGo
Zero’s successful paradigm can be replicated for the game
of Othello (also called Reversi). While being much simpler
than either Chess or Go, this game is still rather sophisticated
and has a considerable strategic depth. The game enjoys a
long history and a rich tradition. Every year an exciting world
championship takes place in which accomplished players from
all over the world vie for the world title.
Our Othello engine is called O LIVAW, a homage to the
famous robot character invented by Isaac Asimov. We tested
the strength of O LIVAW in three different ways. In one
instance, we pitted O LIVAW against Edax, one of the strongest
Othello engines. Perhaps the most interesting aspect of this
set of matches was that O LIVAW managed to beat several
times an opponent that explores tens of millions of positions
in the game tree in the course of a single game. In contrast,
O LIVAW’s search of the game tree was limited to a couple of
thousand positions.
We also tested O LIVAW against (presumably) human players
of varying strength on the web platform OthelloQuest. But the
most exciting challenge was a series of matches against topnotch human players: a national champion and a former world
champion.
The final outcome shows that in a relatively short training
time O LIVAW reached the level of the best human players
in the world. Crucially, this has been achieved by using
very limited resources at very low overall cost: commodity
hardware and free, and thus very limited, cloud services.
II. R ELATED WORK
The success of AlphaGo naturally stimulated several followups. One of the main questions was to determine the level of
generality of the approach. A series of papers showed this
level to be great indeed. One after the other a list of difficult
games fell pray of the RL-with-oracle-advice approach. Silver,
Hubert, Schrittwieser, et al. [2] extended it to Chess and Shogi.

©2022 IEEE. Personal use of this material is permitted. Permission from IEEE must be obtained for all other uses, in any current or future media, including
reprinting/republishing this material for advertising or promotional purposes, creating new collective works, for resale or redistribution to servers or lists, or
reuse of any copyrighted component of this work in other works.


## Page 2

2

Recently Schrittwieser, Antonoglou, Hubert, et al. [3] added
ATARI games to the list. Our work continues this line of
research by adding 8 × 8 Othello to the list, paying special
attention to the cost issue. Indeed, it is not clear a priori
whether the approach scales down in terms of resources.
Although cheaper in some ways, the agents in [2], [3], [4],
and [5] still use thousands of GPU’s or hundreds of TPU’s to
master board games. The recent KataGo [9] reaches the level
of play of ELF using 1/50 of the computation and implements
several techniques to accelerate the learning. However, these
include a set of targets crafted by humans which are very
game-specific1 thereby reducing the generality of the approach
and reintroducing human knowledge in a relevant way.
Successful low-cost reproductions of AlphaGo Zero came
out in recent years, but only for very simple games like
Connect-4 [10] or 6 × 6 Othello [11], for which perfect
strategies are known.
Other works focused on the hyperparameters involved in
AlphaGo Zero, looking for a faster and cheaper training
process. Wang, Emmerich, Preuss, et al. [12] and Young,
Prasad, and Abrams [10] make several experiments in this
direction, while Wu, Wei, Wu, et al. [13] investigates the
possibility of tuning hyperparameters within a single run,
using a population-based approach on Go. We followed some
insights provided by these works as reported in section VI.
Concerning the state-of-the-art of 8 × 8 Othello engines,
algorithms became superhuman before the deep learning era,
a fact heralded by the defeat of the world champion Takeshi
Murakami at the hands of Logistello [14]. Today the strongest
and most popular programs used by top Othello players for
training and game analysis are Saio [15] and the open source
Zebra [16] and Edax [17]. As in chess before AlphaZero [18],
in order to reach the level of world-class players, Othello
engines rely on a highly optimized minimax search [19] and
employ handcrafted evaluation functions based on knowledge
of the game accumulated by human beings2 [16]. Another
key feature used by these more traditional engines are huge
catalogs of opening sequences, distilled and stored in the
course of decades by human players and, more recently, by
software as well. Finally, typically these engines play the
perfect game by sheer computational brute force by expanding
the entire game tree for a large portion of the game, typically
starting 20-30 moves before the end. To summarize, unlike
O LIVAW, traditional Othello engines make crucial use of
knowledge of the game accumulated by humans over many
years and of a massive brute force tree exploration. These are
two important limitations O LIVAW is attempting to overcome.
To the best of our knowledge, the only approach similar
to ours in spirit is a paper by Liskowski, Jaśkowski, and
Krawiec [20] which presents an engine obtained by training a
convolutional neural network (CNN) with a database of expert
moves. The engine however was only able to defeat Edax 2ply (tree search limited to two moves ahead), a level of Edax
that is much weaker than top Othello human players.
1 For instance, a ladder indicator, where ladders are Go-specific tactics
2 For instance, patterns on the edge of the corner of the board, which are
known to be of great importance in Othello.

III. OTHELLO
Othello is a popular board game. Its simple rules are
explained in Figure 1. A typical game lasts for some 60
moves, with an average branching factor of 10. Like Go and
Chess it is a perfect information game. Although simpler than
these two, it has considerable strategic depth. Unlike English
draughts, there is no known perfect strategy that can be played
by computer [21].
Othello is played across the globe. There are professional
players competing in official tournaments organized by world
and national federations. The Othello world championship
takes place every year.
The best software beat humans systematically but, as discussed, they rely on brute force for most of the game. During
the initial stages of the game, they access huge databases of
openings, which are known to be very important in Othello. An
opening lasts between 10 and 20 moves. Furthermore, some
20-30 moves before the end they play the perfect game by
exploring the game tree in its entirety. In the middle game
too, these programs explore hundreds of millions of positions
of the game tree per move, a clear indication of brute force
at play. In contrast, as we shall see, O LIVAW explores only
a few hundreds positions and does not use any database of
openings.
Turn of Black

Turn of White

(c)

(a)

(b)

(d)

Fig. 1. Rules of Othello. Othello is a turn-based game where the black and
white player try to overcome each other in the final domination of an 8x8
board. a. Players move alternately by placing a new disk in an empty square
in order to bracket one or more opponent’s disks between the played disk and
another of its own color already on the board. It is possible to capture disks
horizontally, vertically, and diagonally. Disks can be captured in one or more
directions in a single move, with capture always occurring in a straight line.
Only moves capturing at least one disk are allowed. In the absence of moves
the player must skip the turn. It is not possible to pass the turn if there is
at least one valid move. b. The imprisoned disks change color and become
owned by the player who moved. c. When none of the players can move, for
instance when the board is full, the player with more disks on the board wins.
Here black wins 40-24. d. A game of Othello begins with 4 disks placed in
the center of the board in the shape of an X. Black moves first.

IV. O LIVAW : THE ALGORITHM
The design of O LIVAW, our Othello engine, follows closely
that of AlphaGo Zero [1]. The main difference consists of a
somewhat different and cheaper training process. The network
architecture, while mimicking that of AlphaGo Zero, was
scaled down. Before discussing O LIVAW in detail, it is useful
to describe its basic design.
A. The basic design
Like the AlphaGo programs, O LIVAW uses reinforcement
learning to build an “oracle”, in the form of a deep network fθ


## Page 3

3

(θ denotes the weights of the neural network). Given as input
an Othello game state s, fθ outputs a pair: fθ (s) = (p, v). The
vector p is a probability distribution over the possible moves
from s. Intuitively, the higher the probability the better the
move. The value v is the oracle’s assessment of how good state
s is, ranging from +1 (sure victory) to −1 (certain defeat).
The oracle is used to guide an exploration of the “possible
near futures” by a Monte Carlo Tree Search (MCTS) [22]. To
pick the next move, the game tree rooted at s is explored.
Roughly speaking, in this exploration, the moves that fθ
considers good are explored first (so that the actual branching
factor is limited) and the total number of nodes explored is
limited (in the few hundreds during training and set to one
thousand when playing against humans). The goal of this
exploration phase is to produce a better estimate (π, q) of
state s. When this is done, the best move according to π is
played to reach a new state s0 , and the process is repeated.
What is noteworthy about this process is that while by itself
fθ is a rather weak player, using it in combination with MCTS
gives rise to a very strong one, i.e. the estimates (π, q) are
more reliable than (p, v). Let us call A(f ) the MCTS playing
agent using f as oracle.
The crux of the approach is to generate a sequence of oracles
f0 , f1 , f2 , . . . , ft each better than the predecessors. This is
done by generating a sequence of training sets S1 , S2 , . . . , St
each better than the previous one. Training set Si is used to
train fi . The process is initialized with a deep network f0 with
random weights.
The generic step in this sequence of improvements is as
follows. Let fθ be the current oracle. During the so-called
self-play phase, A(fθ ) plays a batch of games against itself.
During each game a set of states S will be explored. For
each s ∈ S an updated (and hopefully better) assessment
(πs , qs ) will be computed. The set T of pairs {s, (πs , qs )} for
s ∈ S will be added to the training set. The intuition is that
this way we can create a virtuous circle. As the assessments
(πs , qs ) become more and more accurate the training set
becomes better and better. And, as the training set improves
the assessment becomes more accurate.
We remark that the main difference between O LIVAW and
AlphaGo Zero resides in how this training set is constructed.
Instead of {s, (πs , qs )}, AlphaGo Zero only considers pairs
{s, (πs , zs )} where s is actually played during the game,
and zs is the outcome at the end of the game. Thus, zs ∈
{−1, 0, +1}. In contrast, besides this type of pairs, O LIVAW
also adds to the training set pairs {s, (πs , qs )} for which s has
been explored “a lot”. In this way, we collect a larger training
set for the same number of simulated games. This is crucial
since the cost of the self-play phase is the main contributor to
the overall cost. This design choice is discussed in detail in
section IV-B.
Once the new training set is obtained we switch to the
training phase. The current neural network fθ is further trained
with the updated training set. At the end of this training we
have a new configuration fθ0 . We want (p, v) = fθ0 (s) to be
close to (π , ω), where ω can be z or q. So we minimize the
training loss:

L(π, ω, p, v) = (ω − v)2 − π T log p + c||θ||2

(1)

As in AlphaGo Zero, we combine evenly the squared error
on the value and the cross-entropy on the move probabilities,
while the last term penalizes large weights in the neural
network (c = 10−4 ). This L2 regularization is used to prevent
overfitting over the many training phases.
In the final evaluation phase, we verify whether the new fθ0
is stronger than the old fθ . To do so, we pit A(fθ0 ) against
A(fθ ). If the former wins significantly more often than the
latter it becomes the new oracle. Otherwise we go through the
training phase again to produce a new challenger. The whole
process is then repeated. And so on, so forth. For a more
detailed description of the reinforcement learning algorithm
we refer to Silver, Schrittwieser, Simonyan, et al. [1].
B. Low-cost faster training
With respect to AlphaGo Zero, O LIVAW introduces three
main modifications in the training phase.
As remarked, while the training set of AlphaGo consists
only of pairs of the kind {s, (πs , zs )}, where s is a move
actually played during self-play and zs is the outcome at the
end of the game, O LIVAW also considers pairs of the type
{s, (πs , qs )}, where s is a position in the game tree that has
been explored a number of times above a certain threshold.
The threshold value is set dynamically in order to have a
training set twice the size of that used by AlphaGo. In other
words, the number of pairs of type {s, (πs , qs )} is roughly
equal to that of the pairs of type {s, (πs , zs )}. The pairs added
are the ones with the largest number of visits. Our approach
was broadly inspired by the results reported in Young, Prasad,
and Abrams [10].
Adding noisy pairs might not seem a good idea at first.
In fact, using only the final outcome z as a signal has a big
drawback. In a game with multiple errors, every evaluation of
an early position based on the final outcome is almost random,
while q offers a better assessment. On the other hand, q suffers
from the limited horizon of the search; an early position with
positive or negative consequences far ahead in the game may
not be properly evaluated. So, a combination of the two signals
might strike a better balance.
The second variation concerns a dynamic adjustment of the
MCTS. During the self-play phase O LIVAW selects each move
after 100, 200, or 400 MCTS simulations from the current
game state, using a higher number of simulations in the higher
generations3 , as opposed to AlphaGo Zero that stays with 1600
simulations throughout the training run. The rationale is to
move quickly away from early generations, where a dataset
generated by low-depth MCTS still provides enough signal
for an improvement, as noted by Wang, et al. [12].
Finally, O LIVAW uses a dynamic training window. The
training set is a sample of 16, 384, 000 positions (minibatch
size of 1024) from the games generated by the last generations.
We gradually increase the generations included in the training
3 O LIVAW switched to 200 simulations between the 4th and the 5th
generation, and to 400 simulations between the 11th and 12th generation.


## Page 4

4

(a)

(b)

(c)

Fig. 2. Training process. a. Training loss across generations. The stepwise trend is due to the shifting training window. b. Performance of the i-th generation
MCTS agent (continuous line) and number of games played by O LIVAW against itself during training in each generation (bar chart). The ELO ratings were
computed using the evaluation games and the first match vs the national champion Alessandro Di Mattei. c. Absolute largest value drop in a game across
generations. We show the averages using standard deviation as confidence interval.

window from the last two to the last five. The idea is to exclude
quickly the games played by the first very weak generations.
AlphaGo Zero uses as training set a sample of 2, 048, 000 positions from the last 500, 000 games, always taken from games
generated by the last 20 generations. This small modification
proved effective in the Connect4 implementation of AlphaZero
by Young, Prasad, and Abrams [10].
V. R ESOURCES
O LIVAW was entirely developed, trained, and tested on
Colaboratory, a free Google cloud computing service for
machine learning education and research [23].
O LIVAW code is completely written in Python, from the core
MCTS and Neural Network classes implemented in Numpy
and Keras, to the simple GUI based on Matplotlib. The
self-play, training and evaluation phases take place on three
self-contained distinct notebooks sharing the same memory.
Concerning local resources, we took no more advantage than
a laptop equipped with a browser and an Internet connection.
The hardware specifications of a Colaboratory virtual machine at the time of the training were:
• CPU: 1 single core hyper threaded Xeon Processor,
2.3Ghz, 2 threads.
• RAM: ∼12.6 GB.
• Hardware accelerators (if used):
– GPU: 1 Nvidia Tesla K80, 2496 CUDA cores, 12GB
GDDR5 VRAM.
– TPU v2-8: Google Tensor processing unit equipped
with 8 TPU cores.
The generation of games during the self-play phase is the most
computationally expensive process of the learning algorithm.
In our hardware configuration, a single game takes from 6 to
30 seconds, depending on the number of MCTS simulations
per move, due to the high number of GPU calls. The MCTS
run on the CPU, while the deep network fθ run on the GPU.
Game generation can be naturally performed in parallel, by
running several instances of the self-play notebook and saving
the generated datasets on shared memory. This result has been
achieved thanks to an informal crowd computing project, made
possible by the ease with which Colaboratory can be shared.

19 people contributed to the generation of games with their
Google accounts, also using smartphones.
The training phase cannot be executed in parallel but can
be accelerated using the TPU runtime of Colaboratory, the
acceleration factor is approximately 10 with respect to a GPU
K80. A single training phase required ∼1.5 hours.
The evaluation phase consisted of 40 games between agents
of different generations and took less than an hour of GPU run
time.
VI. T HE TRAINING PROCESS
The version of O LIVAW discussed in this article is the result
of a single training run lasting 30 days, 20 generations, and
∼ 50, 000 games. We refer to the i-th generation as the i-th
successful update of the weights of fθ .
Fine-tuning the hyperparameters for 8 × 8 Othello would
have required a number runs incompatible with our main objective of mastering the game with limited resources. Similarly,
ablation studies to determine the effectiveness of our choices
to improve the learning phase would have been prohibitively
costly. As discussed however, these choices find good motivation in previous work, such as Wang, Emmerich, Preuss, et
al. [12] and Young, Prasad, and Abrams [10].
During the training phase, several interesting trends emerged
(please refer to Figure 2). Figure 2 (a) plots the progress of
the loss function across generations. Noticeable jumps take
place when O LIVAW switches from one generation to the next.
Recall that a training set consists of a batch of labeled games
played by the most recent generations (the last two for the
first generations and the last five later on). When the current
oracle is defeated by a challenger, a new generation is born.
The training set is updated by replacing the games played
by the oldest generation with those of the most recent ones.
The sudden drop in the loss can be ascribed to the improved
quality of the new data set. This is an indication that O LIVAW
is learning as generations go by. Other indications are given
by the remaining two plots in Figure 2. The plot in the middle
simply reports the ELO rating of O LIVAW as generations go
by and the number of games played by each generation against
itself. The rightmost plot shows the evolution of an interesting
metric. Recall that the oracle provides two different types of


## Page 5

Olivaw generation

5

20

result trace 1
1

16

0.5
0

12

−0.5
8

−1
1400

1600

1800

2000

2200

Opponent ELO on OthelloQuest

Fig. 3. O LIVAW’s performance on OthelloQuest. The score of different generations of O LIVAW on OthelloQuest. We report the outcome of the last 50
games played by every version of O LIVAW (the initial matches are warm-up games used by the platform to assess the strength of the player and thus are
excluded). Every agent played anonymously using 400 MCTS simulations per move.

evaluation given a state of the game: a probability distribution
over the possible moves from that state and an assessment,
ranging from −1 (certain defeat) to +1 (certain victory), of
how good the current state is for O LIVAW. If the oracle is
good, we expect the latter to change little from one move to
the next. Conversely, a big drop from one state of play to the
next is an indication that the oracle was unable to predict a
very unfavorable move. The plot reports the maximum drop
observed during a generation. It can be seen that the oracle is
also improving according to this measure.
Another interesting fact is reported in Figure 4. It shows
that, similarly to human beginners, early generations correctly
but naively attach much significance to conquering the corners,
gradually improving their appreciation of less conspicuous but
more strategic positions in the middle of the board.

Fig. 4. Location of crucial moves by generation. O LIVAW attributes high
relevance to the conquest of the corners in the early generations, similarly
to human beginners. In later generations, it shifts its “attention” towards the
center of the board, as we would expect from a more experienced player.

A. Details to replicate training conditions:
In the following, we report all salient hyperparameters to
reproduce this work.
In each generation O LIVAW plays ∼ 2500 games against itself (25, 000 in AlphaGo Zero), see Figure 2b. As explained in
Sec. IV-B, each move is selected after 100, 200, or 400 MCTS
simulations. During the self-play phase, the first 20 moves of
each game are selected extracting at random according to π
to favor exploration, the remaining moves are selected taking
argmax(π). As in AlphaGo Zero we use virtual losses [24].
When selecting a move from state s with MCTS, in the
root node we add Dirichlet noise to the prior probabilities
computed by the neural network oracle:
P (s0 , a) = (1 − )pa + xa

x ∈ RB

(2)

Where B is the number of legal moves from s0 , and x
is a point sampled from the symmetric Dirichlet probability
distribution Xα , with α = min(1, 10/B), we used an  = 0.25
as in AlphaGo Zero. A symmetric Dirichlet noise with an
α < 1 tends to unbalance the move probability distribution
π(a|s0 ) towards a specific action, favoring an exploration in
depth of the subsequent variant. In games with high branching
factor, this behavior is desired to preserve the asymmetric
nature of the MCTS search. So, the higher the branching
factor of the game, the lower the α parameter of the symmetric
Dirichlet noise used (α = 0.03 in AlphaGo Zero).
When generating the dataset, not all games are played until
the end to save computation. If during a game a player values
a position under a resignation threshold vresign , the game ends
and the opponent is considered the winner. vresign is chosen
automatically playing a fraction of the games until the end so
that less than 5% of those games could have been won if the
player had not resigned. In early generations O LIVAW plays
10% of the games until the end, i.e. the first 250 games. We
increased progressively this fraction to improve its strength in
finals. This is because, differently from Go, Othello games are
usually played until the very end, when no more moves are
available. (AlphaGo Zero plays always only 10% of the games
until the end).
In the training phase, neural network parameters θ are
optimized using stochastic gradient descent with momentum
λ = 0.9 and a stepwise learning rate annealing. Starting from
a learning rate of 0.003, O LIVAW switched to 0.001 in the 4th
generation and to 0.0001 in the 11th generation.
Concerning the architecture, O LIVAW uses a Residual Network [25] as AlphaGo Zero. The game state input s is a
8 × 8 × 2 binary tensor in O LIVAW, in contrast to the deeper
19 × 19 × 17 binary tensor of AlphaGo Zero. We do not need
layers representing past positions in Othello since the game
state is fully observable from the board position. Even the
information on the player’s turn is not necessary since Othello
is symmetrical with respect to the player, we can assume that
the turn player is always white, flipping all the discs if it is
the turn of black.
Therefore the input s is processed by a single convolutional
block and then by a residual tower of 10 residual blocks (39
in the strongest version of AlphaGo Zero). The output of


## Page 6

6

10M

We tested O LIVAW against Edax [17], arguably the strongest
open-source Othello engine [20]. Like other top traditional
engines, Edax is based on a highly optimized alpha-beta tree

search (negamax) [26] using tabular value functions5 . In what
follows Ek denotes the version of Edax in which the depth
of the alpha-beta search in the game tree is limited to k.
In our comparison, E4, E6, E8 and E10 were used. For the
games we report, Edax used no opening book. Edax is a
deterministic engine and when it played against O LIVAW the
same single game was repeated again and again. To circumvent
this problem we switched to random XOT openings, a popular
Othello variation where the first 8 moves are chosen at
random from a list of 10,784 sequences ending in an almost
even position, i.e. positions judged between -2 and +2 discs
advantage for black by Edax at search depth 16.
The four versions of Edax were pitted against four versions
of the 20th generation of O LIVAW. The four versions deployed
correspond to the maximum number of nodes of the game tree
allowed to be explored and that were set to 400, 1000, 2500,
and 10 thousand. The resulting versions of O LIVAW are
referred to as O-400, O-1000, O-2500, and O-10T.
Several aspects must be considered in order to set up a
comparison between Edax and O LIVAW that is informative as
well as feasible. As far as the former aspect is concerned,
setting limits in terms of wall-clock time for the two agents
would not be very informative. They use different hardware
(GPUs vs CPUs) and are written in different programming
languages. This is why we opted for a machine-independent
measure of computational effort: the number of explored nodes
in the game tree to decide the next move. (In the case of
Edax the depth of the alpha-beta search translates into number
of nodes explored, see below). As for the latter, it seems
reasonable to assume that, while increasing the budget of
explorable nodes makes an agent stronger, sooner or later a
plateau must be reached whereby increasing the budget does
not translate in more strength. In order to compare the best
of the two agents therefore, it is tempting to determine such a
plateau and have the two resulting top versions play each other.
This approach however is completely unfeasible in terms of
resources, especially in our constrained framework.
Thus, we settled for the following: a tournament in which
the eight agents played against each other. A match between
two agents consists of a 10-game series. For every game,
we assigned 1 point for a victory, 0.5 points for a draw,
and 0 points for a defeat. A widespread assessment among
accomplished Othello players is that these four versions of
Edax have a strength that gradually increases from good (E4)
to exceptionally strong (E10) (to the level of the best human
players, if not stronger), thus providing a good benchmark to
assess O LIVAW’s strength. The outcome of the tournament is
reported in Figure 6 (matches) and Table I (leaderboard).
Conforming to intuition, it is apparent that as the exploration
budget increases all agents become stronger. The main takeaway point however is that O LIVAW is competitive against
Edax in spite of the fact that it explores far fewer nodes
in the game tree than its opponent. On average, E4, E6, E8
and E10 explored 10, 000, 50, 000, 250, 000, and 2, 000, 000
nodes to make a move, respectively, whereas we recall that

4 This rating is estimated from the games of a single event only, see https:
//en.wikipedia.org/wiki/Elo rating system.

5 Unfortunately, a detailed description of how these value functions are
obtained is not publicly available, see [20, Section 2] for further details.

2

1M

1/2000

5
2

Positions searched

Amount of search per move Olivaw/Edax

5

1/250

1/50

100k
5
2

10k
5
2

1000
5

1/10

2

100
E10

5

0% 20% 40% 60% 80% 100%

O-1000

2

10

Olivaw wins

Olivaw draws

Olivaw loses

0

10

20

30

40

50

Move number

(a)

(b)

Fig. 5. O LIVAW vs Edax. a. Outcome of four 100-game series between O1000 and E4, E6, E8, and E10. b. Number of game-tree positions searched
by E10 and O-1000 for each move, averaged over 10 games.

the residual tower is then processed by the value head and
the policy head that output respectively the value v of the
position and the move probabilities p. The structure of each
block coincides with the correspondent one of AlphaGo Zero,
except for the output shape of the policy head, 82 + 1 = 65
in O LIVAW instead of 192 + 1 = 362.
VII. ATTAINING WORLD - CLASS LEVEL IN OTHELLO
We tested the strength of O LIVAW in three different ways.
First, by playing anonymous games on the web platform
OthelloQuest. Second, by pitting it against Edax, one of the
strongest open-source Othello engine. And finally, with two
matches against top-notch human players: a national champion
and a former world champion.
A. Matches on the web platform OthelloQuest
During training, the strength of O LIVAW was tested with
a series of anonymous online games against human players
on OthelloQuest, a popular Othello platform which is also
widely used by top human players. O LIVAW was deployed
at generation 8,12,16, and 20 with the number of explorable
nodes in the game tree set at 400. The duration of every game
was set to 5 minutes. In Figure 3 we report the score of
the last 50 games played by each version of O LIVAW. We
excluded the positioning games used by the platform to assess
the level of a new player, which is why we do not report the
games between O LIVAW 20 and opponents ranked at 1400. A
clear improvement can be observed as generations progress.
Performance ratings 4 after these 50 games of generations 8,
12, 16, and 20 are, respectively, 1557, 1687, 2074, and 2100.

B. Matches against Edax


## Page 7

7

O-10T

E10

O-2500

E8

O-1000

O-400

E6

E4

O-10T

-

4.5-5.5

5-5

7-3

10-0

10-0

10-0

10-0

E10

5.5-4.5

-

6-4

8-2

7-3

9-1

9-1

10-0

O-2500

5-5

4-6

-

7.5-2.5

8-2

9.5-0.5

8-2

10-0

E8

3-7

2-8

2.5-7.5

-

4.5-5.5

6.5-3.5

8-2

10-0

O-1000

0-10

3-7

2-8

5.5-4.5

-

6-4

9-1

10-0

O-400

0-10

1-9

0.5-9.5

3.5-6.5

4-6

-

9-1

10-0

E6

0-10

1-9

2-8

2-8

1-9

1-9

-

6-4

E4

0-10

0-10

0-10

0-10

0-10

0-10

4-6

-

Fig. 6. O LIVAW vs Edax: The Tournament. Outcome of a tournament
among the O LIVAW-type agents (O-400, O-1000, O-2500, and O-10T) and
the Edax-type agents (E4, E6, E8, and E10), whereby every agent plays a 10game series against every other agent. Darker (resp. lighter) colours indicate
a favourable (resp. unfavourable) outcome for the agents listed on the left
column.
TABLE I
L EADERBOARD OF THE TOURNAMENT BETWEEN O LIVAW AND E DAX
Points
56,5
54,5
52
36,5
35,5
28
13
4

Player
O-10T
E10
O-2500
E8
O-1000
O-400
E6
E4

max(positions searched per move)
1.0 × 104
(8.3 ± 3.2) × 106
2.5 × 103
(1.1 ± 0.3) × 106
1.0 × 103
4.0 × 102
(1.0 ± 0.2) × 105
(1.7 ± 0.2) × 104

the four versions of O LIVAW explore at most 400, 1000, 2500,
and 10, 000 nodes per move. This overall conclusion is further
exemplified by Figure 5a, which shows the outcome of four
100-game series between O-1000 versus E4, E6, E8 and E10.
As Table I shows, O-10T won the tournament, even if
it lost the series against E10 by a narrow margin. This is
because, interestingly, weak versions of O LIVAW still managed
to occasionally beat the strongest version of Edax.
It is perhaps worth noting that, unlike O LIVAW, Edax can
take advantage of heuristics fine-tuned by humans to choose
when to expend more search. Figure 5b shows the average
number of positions searched during the series between E10
and O-1000. Besides the huge difference in game-tree exploration effort, notice the peak 20 moves before the end. It is
when Edax is programmed to search deeper in preparation for
the endgame.
Overall, the results reported in this section indicate that
O LIVAW is a very strong player, possibly at the level of top
human players. We test this hypothesis in the next section.

Matches against a national champion. Two informal bestof-five series were organized against the Italian champion
Alessandro Di Mattei. They took place between 27 November
and 4 December 2018 in Rome. The first series against Di
Mattei saw the 14th generation of O LIVAW very close to the
national champion, who emerged victorious after two initial
draws. A post-match analysis of the games showed O LIVAW
losing from winning positions in the final moves. This feedback led to the decision of simulating all the subsequent
self-play games until the very end, to strengthen O LIVAW’s
late game. The second series against generation 18 ended
with a resounding 4-0 victory for O LIVAW. This boosted our
confidence and we threw down the gauntlet against a former
world champion. Table II shows the matches against Di Mattei.
Challenging a former World champion. Former world
champion Michele Borassi picked up the gauntlet and a
formal series was organized. The match was sponsored by the
Sapienza Computer Science department and was open to the
public and streamed live over the internet. The formula was
a best-of-three with 30 minutes for each player for the whole
game, as in the world championship. After the good results
against Di Mattei, we decided to keep the MCTS simulations
of the game tree at 1000 -a very small amount of search
per move, insufficient to defeat even beginners for traditional
programs like Edax- and to stop the training at generation 20,
after ∼ 50, 000 games simulated in self-play. In short, Borassi
played against O-1000.
O LIVAW won the first game as black, losing the second and
third one with white. The final score was thus 2-1 against
O LIVAW. All matches are shown in Table II.
Othello players may find interesting move 43. C1 of Borassi
in game 3. It is a highly counter-intuitive move and the only
option to avoid defeat: with a masterstroke the former world
champion snatched victory from the jaws of defeat. Borassi
spent more than one-third of its time on that single move.
O LIVAW did not see it coming, as evidenced by the large value
drop recorded on move 43 (see Figure 7). An act of digital
hubris that proved fatal.

C. Matches against top-notch human players
As a final, and much more enjoyable, battery of tests, we
organized three live series against top human players with the
support of the Italian Othello Federation. Two were against the
2019 Italian champion Alessandro Di Mattei, ranked among
the top 150 Othello players in the world, and one, more
formal challenge, against the former World champion Michele
Borassi, ranked in the top 50 and who finished in the top five
in his last World Othello championship appearance in 20186 .
6 World Othello ratings at the time of matches.

Fig. 7. Match between O LIVAW generation 20 and the former World
champion Michele Borassi, final game. The graph shows the confidence of
winning of O LIVAW; -1 a sure defeat, +1 a sure victory.

VIII. C ONCLUSION
After one month of training, using only free, and quite
limited, cloud computing resources, O LIVAW achieved worldclass level in the game of Othello. The high ELO rating


## Page 8

8

TABLE II
O LIVAW GAMES VERSUS TOP OTHELLO PLAYERS .
Di Mattei
O LIVAW 14
Di Mattei
O LIVAW 14
Di Mattei

O LIVAW 14
Di Mattei
O LIVAW 14
Di Mattei
O LIVAW 14

First match against the national champion Alessandro Di Mattei - Best of 5 - 2018/11/27
32-32 C4E3F6E6F5C5C3C6D3D2E2B3B4C2B6A4B5D6A3A5A6F3F4G4F7D1F1D7E1C1B1G6C7E7F8D8H6F2G1G5C8B8G7B7E8G2A8A7H1G3H2H3H4B2A2A1PAH5PAH8G8H7
32-32 D3C3C4C5B4D2D6C6E6D7B5A3C7C8B6A6E3E7A4F2F8F5F6F4A2E8F7G5G6H6C2B7F3A5A8A1E2B3D8B8B2G4G3B1C1H3F1E1D1G7H4H5A7G1H8G8H7G2H2PAH1
43-21 C4E3F6E6F5C5C3C6D3D2E2B3C1C2B4A3A5B5A6F4F3B6E7D1E1G5G4G6H5D6B1H3H4H6F7F8D8A4A2E8G8G3D7C8B8G7H8H7A7C7H2G2G1B7A8F1F2H1PAA1PAB2
36-28 F5F6E6D6E7G5C5C6C4F3D7D8C7C8F4B6G6G4H5H6H4H3G3B5E3B3B4C3A5A6D3C2D2D1A3H2C1B1F7A4A7B2E2E8G8G7F8H8H7G2F2B7A8B8H1F1G1E1A1A2
33-31 C4E3F6E6F5C5F4G6F7C3H6G4G3D7E7F3F2H3D3E2E1C6D6G5D2C7C8C2B1E8B8F1G1G8H5H4B7B5A5B4F8B6D8A8H2C1D1H7H8G7B2B3A3A4A7A6PAA2PAG2H1PAA1

Di Mattei
O LIVAW 18
Di Mattei
O LIVAW 18

O LIVAW 18
Di Mattei
O LIVAW 18
Di Mattei

Second match against the national champion Alessandro Di Mattei - Best of 7 - 2018/12/04
27-37 C4E3F6E6F5C5C3C6D3D2E2B3B4A3E7C2D6F1D1F4E1C1B6F3B2D7C8G5H4C7D8G6H6H5G4H3H2B7B1B5A8A1A5E8F7G7A4F8H7A6A2H8G8H1G3F2A7B8G1G2
40-24 E6F6F5D6E7G5C5C6E3C4D7F8B4D3C3A3B5B3B6C8A4A5A6A7F4C7G6H6F7G8H4H5H7C2D2F2F3D1E2G2E1C1B1G4F1B2A1A2A8G3E8D8B8B7H8G7H1H2H3G1
27-37 C4E3F6E6F5C5C3C6D3D2E2B3C1C2B4A3A5B5A6B6A4A7E7E1D6D7C8F3C7F8F7G5H4G6H5D1F1F2B1H6H7G4H3F4G3E8B7D8G8B2B8G7A2A1PAG1G2H2H1
45-19 C4E3F6E6F5C5C3B4D3C2D6F4E2F3D2C6G5G4F2G3H3H4B5H6A3B6D7A4A5A6B3C1E1A2D1F1G2E7E8F7H2C8F8D8C7G8B7G6H5H1G1B8G7A8A7B2A1B1PAH8H7

O LIVAW 20
Borassi
Borassi

Borassi
O LIVAW 20
O LIVAW 20

Match against the former World champion Michele Borassi - Best of 3 - 2019/01/19
35-29 E6F4C3C4D3D6F6E7F3C5F5G4B5G5C6E3D7B4G6F7E2C8B6C7A5H5E8F2B3F8D8E1H6A4A3C2C1A7H3H4A6A2D2D1G3G2H1H2B2B8A8B7A1B1G8G7H8H7F1G1
35-29 D3C5F6F5E6E3C3D2F4F3C2G4D1D6E2F2G3H4G1F7H3G6C4H2G5B4H5H6E7B3C7C6D7D8B5A5E8F8A6C8A4F1E1B1B6A2C1H1A3A7G7G8H8H7B7B2A1A8B8G2
47-17 D3C5F6F5E6E3C3D2F4F3C2G4D1D6E2F2G3G5E1F1G1D7H5G6H6H3C4B4H7H2F7B3B6F8G7C6A3A6A5A4B5B1C1H1A7A2A1B7E8D8A8C7B2G8G2E7H8B8H4C8

reached on the popular web platform OthelloQuest, the winning challenges against the strongest open-source Othello
engine Edax, the victory against national champion Alessandro
Di Mattei, and the honorable defeat against former World
champion Michele Borassi corroborate this assessment.
Differently from traditional Othello engines like Edax, O LI VAW reached these results using a minimal amount of search
per move, and learned its value function completely from
scratch, like AlphaGo Zero. The amount of training required
was ∼ 50, 000 games played against itself. Differently from
its illustrious predecessor, O LIVAW maximizes the information
extracted from each game by adding to the training set also
positions not played but largely explored by the agent.
The level of play reached by O LIVAW is not yet superhuman
however. This would be the natural next step for O LIVAW and
is left for future work. To be interesting, such an achievement
should come within the same resource-limited paradigm, using
a limited amount of computational time and power in the
training phase and a small number of MCTS simulations per
move during matches against a human opponent.
ACKNOWLEDGMENTS
This research was partially supported by a Google Focused
Award and by BICI, the Bertinoro International Center for
Informatics.
We thank Alessandro Di Mattei and Michele Borassi for
agreeing to play against O LIVAW; Paolo Scognamiglio and
Alessandro Di Mattei for introducing us to the Othello world
and the helpful discussions on O LIVAW’s style of play, Roberto
Sperandio for the gripping match commentary, Benedetto
Romano for the discussion on traditional engines, Leonardo
Caviola for having introduced the public to Othello during the
match-day, and the whole Italian Othello Federation.
We thank all the game generators: Dario Abbondanza,
Armando Angrisani, Federico Busi, Silva Damiani, Paola
D’Amico, Maurizio Dell’Oso, Federico Fusco, Anna Lauria,
Riccardo Massa, Andrea Merlina, Marco Mirabelli, Angela
Norelli, Oscar Norelli, Alessandro Pace, Anna Parisi, Tancredi
Massimo Pentimalli, Andrea Santilli, Alfredo Sciortino, and
Tommaso Subioli.

R EFERENCES
[1]

[2]

[3]

[4]

[5]
[6]
[7]

[8]
[9]
[10]
[11]
[12]
[13]
[14]
[15]
[16]
[17]
[18]

D. Silver, J. Schrittwieser, K. Simonyan, I. Antonoglou, A. Huang,
A. Guez, T. Hubert, L. Baker, M. Lai, A. Bolton, Y. Chen, T. Lillicrap,
F. Hui, L. Sifre, G. van den Driessche, T. Graepel, and D. Hassabis,
“Mastering the game of Go without human knowledge,” Nature,
vol. 550, no. 7676, 2017.
D. Silver, T. Hubert, J. Schrittwieser, I. Antonoglou, M. Lai, A. Guez,
M. Lanctot, L. Sifre, D. Kumaran, T. Graepel, T. Lillicrap, K. Simonyan, and D. Hassabis, “A general reinforcement learning algorithm
that masters chess, shogi, and Go through self-play.,” Science, vol. 362,
no. 6419, pp. 1140–1144, 2018.
J. Schrittwieser, I. Antonoglou, T. Hubert, K. Simonyan, L. Sifre,
S. Schmitt, A. Guez, E. Lockhart, D. Hassabis, T. Graepel, et al.,
“Mastering atari, go, chess and shogi by planning with a learned
model,” Nature, vol. 588, no. 7839, pp. 604–609, 2020.
Y. Tian, J. Ma, Q. Gong, S. Sengupta, Z. Chen, J. Pinkerton, and
L. Zitnick, “Elf opengo: An analysis and open reimplementation of
alphazero,” in International Conference on Machine Learning, PMLR,
2019, pp. 6244–6253.
B. Lee, A. Jackson, T. Madams, S. Troisi, D. Jones, X. X, and Y. Y,
“Minigo: A case study in reproducing reinforcement learning research,”
in RML@ICLR, 2019.
D. Amodei and D. Hernandez. (2018). “AI and Compute,” [Online].
Available: https://openai.com/blog/ai-and-compute/.
O. Vinyals, I. Babuschkin, W. M. Czarnecki, M. Mathieu, A. Dudzik,
J. Chung, D. H. Choi, R. Powell, T. Ewalds, P. Georgiev, et al.,
“Grandmaster level in StarCraft II using multi-agent reinforcement
learning,” Nature, vol. 575, no. 7782, pp. 350–354, 2019.
J. Pachocki, G. Brockman, J. Raiman, S. Zhang, H. Pondé, J. Tang,
F. Wolski, C. Dennison, R. Jozefowicz, P. Debiak, et al., “OpenAI
Five,” 2018. [Online]. Available: https://openai.com/blog/openai-five/.
D. J. Wu, “Accelerating self-play learning in go,” arXiv preprint
arXiv:1902.10565, 2019.
A. Young, A. Prasad, and I. Abrams. (2018). “Lessons From Implementing Alpha Zero,” [Online]. Available: https://link.medium.com/
ylGDD6F7V9.
N.-Y. Chang, C.-H. Chen, S.-S. Lin, and S. Nair, “The big win strategy
on multi-value network: An improvement over alphazero approach for
6x6 othello,” in Proc. ICML, 2018, pp. 78–81.
H. Wang, M. Emmerich, M. Preuss, and A. Plaat, “Hyper-parameter
sweep on alphazero general,” arXiv preprint arXiv:1903.08129, 2019.
T.-R. Wu, T.-H. Wei, I. Wu, et al., “Accelerating and improving
alphazero using population based training,” arXiv:2003.06212, 2020.
M. Buro, “Logistello: A strong learning othello program,” in 19th
Annual Conference Gesellschaft für Klassifikation eV, vol. 2, 1995.
B. Romano, “SAIO: Un sistema esperto per il gioco dell’othello
(Italian),” Ph.D. dissertation, University of Naples Federico II, 2009.
G. Andersson. (1997). “Zebra,” [Online]. Available: http://radagast.se/
othello/zebra.html.
R. Delorme. (1998). “Edax,” [Online]. Available: https://github.com/
abulmo/edax-reversi (visited on 09/19/2020).
G. Kasparov, “Chess, a Drosophila of reasoning.,” Science (New York,
N.Y.), vol. 362, no. 6419, p. 1087, 2018.


## Page 9

9

[19]
[20]
[21]
[22]

[23]

[24]
[25]
[26]

J. v. Neumann, “Zur theorie der gesellschaftsspiele (german),” Mathematische annalen, vol. 100, no. 1, pp. 295–320, 1928.
P. Liskowski, W. Jaśkowski, and K. Krawiec, “Learning to play othello
with deep neural networks,” IEEE Transactions on Games, vol. 10,
no. 4, pp. 354–364, 2018.
J. Schaeffer, N. Burch, Y. Björnsson, A. Kishimoto, M. Müller, R.
Lake, P. Lu, and S. Sutphen, “Checkers is solved,” science, vol. 317,
no. 5844, pp. 1518–1522, 2007.
C. B. Browne, E. Powley, D. Whitehouse, S. M. Lucas, P. I. Cowling,
P. Rohlfshagen, S. Tavener, D. Perez, S. Samothrakis, and S. Colton,
“A survey of Monte Carlo Tree Search Methods,” IEEE Transactions
on Computational Intelligence and AI in games, vol. 4, no. 1, pp. 1–43,
2012.
T. Carneiro, R. V. M. Da Nóbrega, T. Nepomuceno, G.-B. Bian,
V. H. C. De Albuquerque, P. P. Reboucas Filho, and X. X, “Performance analysis of google colaboratory as a tool for accelerating deep
learning applications,” IEEE Access, vol. 6, pp. 61 677–61 685, 2018.
R. B. Segal, “On the scalability of parallel uct,” in International
Conference on Computers and Games, Springer, 2010, pp. 36–47.
K. He, X. Zhang, S. Ren, and J. Sun, “Deep residual learning for image
recognition,” in Proceedings of the IEEE conference on computer
vision and pattern recognition, 2016, pp. 770–778.
D. E. Knuth and R. W. Moore, “An analysis of alpha-beta pruning,”
Artificial intelligence, vol. 6, no. 4, pp. 293–326, 1975.
