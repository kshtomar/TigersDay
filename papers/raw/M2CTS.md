## Page 1

1

arXiv:2401.16852v3 [cs.LG] 17 Jun 2025

Checkmating One, by Using Many: Combining
Mixture of Experts with MCTS to Improve in Chess
Helfenstein Felix∗ Computer Science Department
TU Darmstadt
Darmstadt, Germany
felix.helfenstein@stud.tu-darmstadt.de
Czech Johannes∗ Artificial Intelligence and Machine Learning Lab
TU Darmstadt
Darmstadt, Germany
johannes.czech@cs.tu-darmstadt.de
Blüml Jannis∗ Artificial Intelligence and Machine Learning Lab, Hessian Center for Artificial Intelligence
(hessian.AI)
TU Darmstadt
Darmstadt, Germany
blueml@cs.tu-darmstadt.de
Eisel Max Computer Science Department
TU Darmstadt
Darmstadt, Germany
max.eisel@stud.tu-darmstadt.de
Kersting Kristian Artificial Intelligence and Machine Learning Lab, Hessian Center for Artificial Intelligence
(hessian.AI), Centre for Cognitive Science, German Research Center for Artificial Intelligence (DFKI)
TU Darmstadt
Darmstadt, Germany
kersting@cs.tu-darmstadt.de

Abstract—In games like chess, strategy evolves dramatically
across distinct phases — the opening, middlegame, and endgame
each demand different forms of reasoning and decision-making.
Yet, many modern chess engines rely on a single neural network
to play the entire game uniformly, often missing opportunities
to specialize. In this work, we introduce M2CTS, a modular
framework that combines Mixture of Experts with Monte Carlo
Tree Search to adapt strategy dynamically based on game
phase. We explore three different methods for training the
neural networks: Separated Learning, Staged Learning and
Weighted Learning. By routing decisions through specialized
neural networks trained for each phase, M2CTS improves both
computational efficiency and playing strength. In experiments
on chess, M2CTS achieves up to +122 Elo over standard singlemodel baselines and shows promising generalization to multiagent domains such as Pommerman. These results highlight
how modular, phase-aware systems can better align with the
structured nature of games and move us closer to human-like
behavior in dividing a problem into many smaller units.
Index Terms—Mixture of Experts, Game Phases, Chess,
Monte-Carlo Tree Search, AlphaZero

I. I NTRODUCTION
Chess has long stood as a benchmark for artificial intelligence — not just because of its complexity but also
∗ These authors contributed equally.

because of its potential to reveal the limits and capabilities of
reasoning systems. Its rich structure, long-term dependencies,
and diverse tactical and strategic demands make it a valuable
testbed for learning and planning algorithms. Systems like
AlphaZero [Silver et al., 2018] have achieved remarkable
success by combining deep reinforcement learning with Monte
Carlo Tree Search (MCTS), reaching superhuman performance
through self-play alone.
However, these systems treat the game as a single, uniform
problem, relying on one neural network to make decisions
across all stages — from the structured precision of the
opening, to the tactical depth of the middlegame, to the
calculation-heavy endgame. While this simplifies architecture
and training, it may overlook the reality that each phase poses
fundamentally different challenges. In contrast to the early
game’s reliance on well-established theory and position development, the endgame often requires fine-grained calculation
under constrained material.
One concrete issue that arises from this design is data
imbalance. Because most training positions come from the
middlegame, models tend to overfit to this phase, often
underperforming in openings and endgames, where data is
scarcer and strategic demands differ [McIlroy-Young et al.,
2020, 2022, Pálsson and Björnsson, 2023]. This bias not
only affects evaluation accuracy but can also limit the agent’s


## Page 2

2

ability to discover effective play in underrepresented regions
of the game tree.
Despite clear structural differences between the opening,
middlegame, and endgame, state-of-the-art engines such as
AlphaZero [Silver et al., 2018], MuZero [Schrittwieser et al.,
2020], and Stockfish NNUE [Nasu, 2018] continue to rely
on monolithic architectures trained uniformly across all game
phases. This uniform treatment simplifies training but raises
an important question: Can we build phase-aware architectures
— models that adapt their internal reasoning to match the
shifting demands of the task [Agarwala et al., 2021, Dobre
and Lascarides, 2017b]?
To explore this direction, we propose M2CTS, a modular
framework that integrates Mixture of Experts (MoE) [Jacobs
et al., 1991] into an AlphaZero-style MCTS engine. As
illustrated in Fig. 1, M2CTS dynamically selects between
specialized neural networks — each trained for a specific
phase — to evaluate game states during search. By
explicitly modeling the temporal structure of the game,
M2CTS improves both computational efficiency and strategic
accuracy. In chess, it achieves up to +122 Elo compared to
standard single-model baselines, and demonstrates promising
generalization to multi-agent domains such as Pommerman.
These results suggest that even coarse-grained phase
segmentation can provide meaningful gains, supporting the
case for modular architectures in long-horizon, structured
decision-making tasks.
To summarize, our contributions are as follows:
(i) We propose M2CTS , integrating MoE into MCTS frameworks like AlphaZero.
(ii) We show that a simple separated learning strategy is
as effective, or even more so, than complex alternatives
when sufficient data is available.
(iii) Our modular architecture can outperform comparable
monolithic approaches in practice.
We first describe M2CTS , covering phase-specific MoE
design and four training strategies. Next, we evaluate its
performance against traditional single-network models. Lastly,
we discuss related work, implications, and limitations.
II. M2CTS: M ODULAR S EARCH WITH P HASE -S PECIFIC
N EURAL E XPERTS
M2CTS integrates the MoE model into MCTS to optimize
strategic decision-making in chess engines. By leveraging
phase-specific expert models, M2CTS dynamically adapts its
strategy as the game progresses. In this work, we will use
chess as an example for explaining the methodology and as
an environment for our experimental section. This section
explains the gating mechanism that categorizes game states
and activates the appropriate expert model and give insight in
the training strategies for our experts.
A. Game Phase Definitions as Gating Mechanism
The MoE framework consists of multiple specialized neural
networks, or “expert networks,” each designed to handle a

specific game phase, cf. m1 , ...mn in Fig. 1.
These experts are guided by a “gating mechanism” that
evaluates the current game state and selects the appropriate
expert based on predefined phase criteria, as illustrated in
Fig. 1, where it is displayed as G. In this work, coming
from chess, we define these game phases as the opening,
middlegame, and endgame, each with its own unique strategic
demands.
To classify the game phase, we utilize the well-defined
phase definitions from Lichess1 , a widely-used open-source
chess platform. These definitions consider factors such as
piece count, board complexity, and back-rank vulnerability
to determine the phase of the game. The gating mechanism
analyzes the board state in real-time and activates the expert
model that best suits the current phase, ensuring that the chess
engine adapts its strategy dynamically. This approach provides
a holistic perspective on the game’s progression, enabling us
to determine the phase of any given game state independently
while maintaining the Markov property, crucial for accurate
decision-making without historical dependencies. Additionally, this intuitive method accommodates transitions between
phases based on the current board state, ensuring strategic
adaptability throughout the game. For a detailed exploration of
the Lichess phase definitions, please refer to the appendix. The
distribution of game phases using these criteria is visualized
in Fig. 2. There exist several combination strategies for MoE
models, with averaging and the max operator being the most
common [Yang and Browne, 2004]:
y=

n
X

Gi (x)mi (x) or

i

y = max (mi (x))
Gi (x)

(1)

For this work, we adopt the max operator for its clarity
in selecting a single, relevant phase, thus eliminating the
possibility of ambiguous phase assignments. This method
of pre-defined input segmentation streamlines the learning
process by ensuring each expert focuses solely on its designated phase. Additionally, it brings significant computational
efficiencies, as it requires inference from only one expert
model mi at a time. However, this approach assumes accurate
and classifiable game phases. While training a gating network
could potentially improve adaptability by learning from the
data, we have chosen not to pursue this due to the added
complexity and the risk of overfitting. Instead, we prioritize a
straightforward, rule-based gating mechanism that effectively
leverages established phase definitions to enhance performance
without the uncertainties associated with training.
B. Phase Definitions and Working in Batches.
The ideal scenario involves querying always the appropriate
network, aligned with the current phase of the MCTS position.
However, this approach becomes impractical for MCTS with
batch sizes larger than one, which are commonly used to improve GPU utilization. Larger batch sizes necessitate buffering
multiple positions before neural network inference, leading
to reduced node statistics updates and can end in querying
1 https://lichess.org/, accessed 2024-05-22


## Page 3

3

MCTS: Selection + Expansion

M2CTS: Assignment

Gating

M2CTS: Evaluation

Opening

Opening

Middlegame

Middlegame

Endgame

Endgame

Phases

Experts

State
MCTS: Backpropagation

Fig. 1: M2CTS incorporates MoE-enhanced MCTS through phase-based model selection. M2CTS splits the original simulation
phase into two distinct phases. First, we need to categorizing game states into phases using a gating mechanism in the
Assignment phase, then selecting models for evaluation and backpropagation (Evaluation phase).

Positions

1000

Opening
Middlegame
Endgame

750
500
250
0

0

10

20

Move

30

40

50

Fig. 2: Splitting the test data into 3 phases: opening, middlegame and endgame. A detailed distribution of positions
across the three game phases based on the Lichess phase
definition, aggregated by move number. The average starting
moves of the middlegame (11.89 ± 2.97) and the endgame
(29.15 ± 7.44) are marked by vertical lines.

multiple networks since the batch has not one isolated phase
anymore.
To tackle this issue, we devised a strategic approach for
handling larger batches to reduce the computational load again.
When faced with a batch size greater than one, we analyze all
positions within the batch to determine the dominant game
phase. The network of experts aligned with this dominant
phase is then applied to the entire batch. While this adaptation may sometimes process instances with a less-than-ideal
expert network, such instances are expected mainly during
phase transitions. In such scenarios, even if positions are
incorrectly processed, they remain close to their appropriate
phase, minimizing any compromise in prediction accuracy.
This modification is crucial for optimizing GPU efficiency and
effectively managing larger batch sizes, important aspects in
computation chess.

C. Training Phase-Specific Experts
Training an expert for a specific game phase can be as easy
as classifying the data in a first step and splitting the training
set into n parts. However, ensuring that each expert captures
the nuances and transitions between phases could require more
than just isolated training, like a comprehensive understanding
of how the phases interact and evolve throughout the game.

For this, we considered three distinct training methodologies
T1–T3.
T1 – Separated Learning. This approach focuses on training
each of the three expert networks exclusively on positions relevant to their corresponding game phases. By
restricting the input space to specific phases, we facilitate
focused expertise development, which in turn bolsters parameter counts without sacrificing inference speed. This
method’s simplicity allows parallelized training across
experts, leading to significant reductions in training time.
Although it ensures in-depth phase-specific knowledge,
its drawback lies in potential challenges with transition
nuances between phases. However, the method’s efficiency and specificity maintain training times comparable
to single-network approaches.
T2 – Staged Learning. In this setup, knowledge is progressively transferred between phases, allowing earlier-stage
learning to inform later-phase behavior. This can be done
either by training sequentially on phase-specific data or
by fine-tuning from a model trained on the full game.
While this promotes broader understanding and aligns
with transfer learning principles, it can also introduce
challenges such as increased training time and the risk
of forgetting earlier phase-specific patterns.
T3 – Weighted Learning. This strategy emphasizes different
sample weights in the loss function based on their game
phase during training. For balancing, we employ
B

Lweighted =

1 X
wn L(xn )
B n=1

(2)

where, B is the batch size, wn the weight of a specific
sample, and L(xn ) the regular sample loss. To prioritize
the samples from the actual phase, we introduce the
parameter a ≥ 1.0, which balances the weights of the
actual phase (wmain ) and the ones of all other samples
(wother ): wmain = a · wother . This approach ensures a consistent magnitude of loss across training and evaluation
by normalizing the sample weights to maintain an average
sample weight close to 1.0. Notably, the test set remains
unweighted for fair performance comparison.
Each of these approaches is designed to enhance the MoE
model’s performance in MCTS. The detailed configurations


## Page 4

4

Opening

Is Minibatch
Yes Yes
complete?

Middlegame Opening

Opening

Majority Vote for
Phase Selection

Evaluate use
Opening Model

......

No

Opening

Opening

Fig. 3: MCTS in combination with MoE can be used for batch sizes greater than 1. Each sample is assigned to its phase while
allocating a new mini-batch during the MCTS search. When a mini-batch is complete, majority vote selection is used to select
the model that contains the most samples of its associated phase. This model is then used to evaluate all samples from this
mini-batch ensuring efficient and phase-focused processing.

and outcomes of these training strategies are further elaborated
in the experimental section.
III. E XPERIMENTAL E VALUATION
We empirically evaluate M2CTS across a range of settings
to assess its effectiveness. Our experiments are guided by the
following research questions:
(Q1) Does M2CTS improve in performance over classical
MCTS?
(Q2) How do training strategies, expert composition, and
gating mechanisms affect the performance and efficiency
of M2CTS?
(Q3) Can M2CTS generalize beyond chess?
A. Experimental Setup.
We evaluate M2CTS under a range of controlled settings.
During training, the model is evaluated every 500 iterations
on both a dedicated validation set and all four test subsets
(opening, middlegame, endgame, and no-phase). We save
checkpoints whenever the current evaluation loss improves
over the best previously recorded value. The final model is
selected from the last such checkpoint, representing the best
validation performance.
The backbone of our neural network architecture is RISEv3.3, a mobile convolutional network adapted from RISEv2 [Czech et al., 2020]. It incorporates residual blocks
and dual output heads for value and policy prediction, and
is further enhanced with 5 × 5 convolutions and Efficient
Channel Attention (ECA) modules [Wang et al., 2020]. A
detailed architecture diagram and explanation are provided in
the appendix.
We adopt the input and output encoding from Czech et al.
[2024]. The input consists of a stack of spatial planes encoding
piece positions, the previous eight moves, castling rights, material balance, and auxiliary metadata. Our framework builds
on the ClassicAra variant of CrazyAra, designed specifically
for classical chess.
We use training and test data derived from the KingBase
Lite 2019 database2 , which contains over one million games
2 https://archive.org/details/KingBaseLite2019, accessed 2024-05-22

played by players rated 2200 Elo or higher. Games with fewer
than five moves are excluded to filter out pre-arranged draws
or corrupted records.
To improve training stability, we implement a loss spike
recovery mechanism. If the validation loss increases sharply
(by a factor of s = 1.5 or more), the model reverts to
the previous best checkpoint. This helps prevent catastrophic
performance drops and promotes steady convergence.
Our main evaluation consists of a 1000-game match using
AlphaZero-style MCTS. We report Elo ratings for each configuration and compute 95% confidence intervals using the
method from the Cutechess framework3 .
Hyperparameters and train/test splits follow those used in
ClassicAra, which has demonstrated competitive results in
tournament settings. Full configuration details are available in
the appendix. Training was conducted on 1–2 NVIDIA A100
GPUs; full runtime and resource usage details are reported in
the appendix.
B. Performance Evaluation (Q1).
M2CTS outperforms classical MCTS. Elo is a widely
used metric for measuring relative playing strength in chess,
with top engines like Stockfish, Leela, and ClassicAra reaching
ratings above 3300 in competitive settings.
In our experiments, we trained phase-specific expert models
using several learning strategies, introduced in Section II and
evaluated their combined performance within the M2CTS
framework. As shown in Table I, Table II, and Fig. 4, M2CTS
consistently improves over the single-model MCTS baseline.
On average, our modular approach yields gains between 55
and 122 Elo points, depending on the training setup, with
separated and staged learning performing best.
While M2CTS does not yet match the performance of
elite engines like Stockfish (cf. Table III), it demonstrates
substantial progress over traditional MCTS, highlighting
the benefit of incorporating game-phase specialization.
These results suggest that integrating modular, context-aware
strategies into high-performance engines could be a promising
3 https://github.com/cutechess/cutechess, accessed 2024-05-22


## Page 5

5

Batch Size
Elo Gain vs. classical MCTS
Separated Learning
Staged Learning
Weighted Learning (a = 4)
Weighted Learning (a = 10)

1

8

16

32

64

Average

106.89 •
111.68 •
25.61 •
50.41 •

123.45 •
120.81 •
23.20 •
52.42 •

126.81 •
122.49 •
23.52 •
56.33 •

124.36 •
125.00 •
22.28 •
63.55 •

129.49 •
125.55 •
21.31 •
56.51 •

122.20 •
121.11 •
23.18 •
55.84 •

TABLE I: M2CTS outperforms (•) our baseline “one-for-all” MCTS approach in direct comparison. This table presents the
relative Elo gains achieved by our different training approaches over our baseline model across different batch sizes. The
rightmost column aggregates the average Elo gain across all 55 experiments conducted for each method. A higher Elo value
correspond to a higher difference in playing strength in favor of M2CTS over MCTS. The highest Elo gain is marked bold.
A more detailed version can be found in the appendix.

175
150
125

600

100
75

Stockfish 16.1 (4k Nodes)

Batch Size: 1
Batch Size: 8
Batch Size: 16
Batch Size: 32
Batch Size: 64

50
25
0
500

1000

1500

2000

Number of Nodes

2500

3000

Fig. 4: M2CTS outperforms standard MCTS. Utilizing the
separated learning strategy outlined in Section II-C, achieves
up to 150 Elo points more than our ’one-for-all’ baseline.
This increase in performance was consistently observed across
a range of experiments, involving various batch sizes, and
different tree complexities, measured in terms of nodes per
tree. The dashed line serves as a reference point and represents
the relative Elo of Stockfish 16.1 limited to 4000 nodes
compared to the ’one-for-all’ baseline with 3200 nodes.

Elo

Relative Elo

MCTS
M2CTS Seperated Learning
M2CTS Staged Learning

800

400
200
0
0

2

4

6

Number of Model Updates

8

10

Fig. 5: M2CTS using staged learning outperforms MCTS
during selfplay when starting from random weight initialization by more than 100 Elo points after 10 model updates.
M2CTS with separated learning lacks behind by about 100
Elo after 10 model updates.
each phase — offers a more robust foundation for phase-aware
decision-making.
C. Dissecting Architectural and Expert Design (Q2).

direction for future work.
M2CTS achieves higher Elo than MCTS in reinforcement learning from random initialization. We evaluate
M2CTS in a reinforcement learning (RL) setting where models start from random initialization and improve through selfplay. We compare three configurations: (1) a classical MCTS
baseline using a single network, (2) M2CTS with separated
learning, and (3) M2CTS with staged learning. All models
are trained for 10 update cycles using a shared replay buffer
and fixed training budget. Each experiment is repeated across
three random seeds. Full training details are provided in the
appendix. As shown in Figure 5, the staged learning variant of
M2CTS achieves the highest Elo, outperforming the MCTS
baseline by over 100 Elo points after training. In contrast,
M2CTS with separated learning underperforms relative to
the baseline. These findings suggest that when learning from
scratch, a staged curriculum — in which a general model is
first trained on the full dataset and subsequently fine-tuned for

More complex training strategies do not outperform
simple dataset splitting. We compare three expert training
strategies: (i) simple dataset splitting (separated learning),
(ii) staged learning, and (iii) weighted learning across all
phases. In the supervised setting, separated learning — where
each expert is trained only on data from its respective phase
— consistently achieves the highest Elo (see Table I). This
may stem from reduced task interference and more stable
optimization when training is isolated per phase.
Despite their greater complexity, neither staged nor
weighted learning outperforms this simpler baseline in the
supervised setup. Only in the reinforcement learning setting,
where much less data is available for each model update,
does staged learning provide a clear advantage, outperforming
separated learning by roughly 200 Elo points.
In weighted learning, increasing the specialization factor
(a = 10 vs. a = 4) yields better performance. This suggests
that emphasizing phase-relevant data may help bridge the gap
— but comes at a cost. Weighted learning requires processing


## Page 6

6

120

Opening Expert
Middlegame Expert
Endgame Expert

100

0

Relative Elo

Relative Elo

80

100

60
40
20
0

200
300

20
40

Lichess
Move Count 2
Move Count 3
Move Count 4
Move Count 5

100

400

0

500

1000

1500

2000

Number of Nodes

2500

3000

Fig. 6: Expert models are especially helpful in middle- and
endgame. This figure shows the relative Elo gains achieved by
selectively deploying individual phase experts within MonteCarlo Tree Search (MCTS), compared to using a baseline
network for all phases. The experts, derived from our separated learning approach, exhibit notable strengths in both the
middlegame and endgame phases of chess. The experiments
were conducted using a consistent batch size of 64.

the full dataset for each expert, effectively tripling training
time compared to separated learning , making it less sampleefficient and more resource-intensive.
Based on our experiments, we find separated learning to be
the most effective and efficient training method in supervised
scenarios with a lot of training data, and do not recommend
weighted learning due to its inferior performance and higher
cost.
Middlegame and endgame experts contribute most to
performance, while the opening expert is limited by data
constraints. To assess the individual impact of each phasespecific expert in M2CTS , we conducted ablation tournaments
where only one expert model was active for its corresponding
phase, while a baseline model was used for all others. As
shown in Fig. 6, both the middlegame and endgame experts
yielded significant Elo gains, confirming their effectiveness in
capturing the strategic and tactical patterns of their respective
phases over the baseline model. In contrast, the opening expert
offered little to no improvement and occasionally underperformed relative to the baseline. This underperformance appears
linked to several data-related factors. The opening dataset
lacked sufficient diversity, which—combined with a mismatch
between training and validation distributions—likely led to
overfitting on specific openings. Additionally, the opening
expert’s limited exposure to downstream consequences during
training may have hindered its ability to accurately evaluate
early-game positions in context.
These results illustrate that not all game phases benefit
equally from specialization and highlight the importance of
phase-specific data quality. In modular systems like M2CTS,
expert utility depends not only on model capacity but also
on having sufficiently diverse and contextually relevant data

0

500

1000

1500

2000

Number of Nodes

2500

3000

Fig. 7: Game phase definitions strongly influence the MoE
performance. Our analysis shows that simplistic approaches,
such as relying only on move counts, lead to suboptimal
phase categorization and consequently to inferior performance.
In contrast, adopting the Lichess phase definition leads to a
significant performance improvement.

aligned with the task’s structure. This emphasizes the need for
targeted data curation and evaluation design when deploying
modular learning systems in structured domains like chess.
Effective gating requires semantically meaningful phase
definitions informed by domain understanding. We began
with the traditional three-phase division of chess—opening,
middlegame, and endgame—based on long-established concepts from chess theory and practice. This classical structure
reflects intuitive shifts in strategy and board dynamics recognized by both human players and chess literature. However,
we questioned whether such domain-specific knowledge is
necessary for defining effective phases in our framework.
Could phase definitions be simplified, or even derived without
expert insight?
To explore this, we experimented with alternative partitions
based purely on the move number, aiming to test if temporal
cues alone could serve as a proxy for strategic transitions.
Specifically, we divided the dataset into 2, 3, 4, and 5 equalsized segments according to move count, creating multiple
versions of phase definitions with similar data volume per
partition. Figure 7 presents the Elo comparisons across these
configurations.
The results show that increasing the number of phases
does not consistently improve performance; instead, alignment
between phase boundaries and meaningful strategic shifts in
the game is essential. Notably, the 3-phase model based on
Lichess metadata outperforms a 3-phase model using only the
move counter, indicating that domain-informed segmentation
is more effective than naive time-based clustering.
These findings suggest that building an effective gating
mechanism requires more than just uniform splits—it benefits
from conceptually grounded phase definitions that reflect
actual shifts in strategic intent. This insight extends beyond
chess, reinforcing a broader principle: when designing


## Page 7

M2CTS
MCTS

100

Relative Elo

50
0
50
100
tiny

small

Network Size

normal

Fig. 8: M2CTS using sperated learning outperforms standard
MCTS at smaller model sizes. Elo was measured in a roundrobin tournament with a fixed 800 number of nodes per move
using different sizes of the AlphaVile Czech et al. [2024]
architecture. All agents were trained on the KingBase Lite
2019 dataset.

Win rate against Simple-C opponents

7

0.75
0.70
0.65
0.60
0.55
SP-M2CTS MIXEDNESS
SP-M2CTS STEPS
SP-M2CTS LIVING_OPPONENT
SP-MCTS

0.50
0.45

0 50100

250

500

Number of Nodes

1000

Fig. 9: M2CTS improves performance in the Pommerman Resnick et al. [2018] environment for small networks.
All networks were trained for five epochs using separated
learning on a dataset generated by a simple agent heuristic.
The win rate is measured in the “free-for-all” game mode,
where our agent plays three simple agents using single player
(SP) M2CTS/MCTS search.

modular systems, the quality of task segmentation plays a
critical role in downstream performance.
M2CTS with seperated learning requires sufficient data
to outperform MCTS in separated learning. To understand
how dataset size and model capacity affect M2CTS , we
conducted two scalability experiments. First, we used the
AlphaVile architecture Czech et al. [2024], which is available
in multiple sizes (tiny, small, normal), and trained both singlemodel and MoE variants on our standard dataset. We then
measured relative Elo differences between the monolithic and
modular approaches (see Fig. 8). In the second experiment,
we reduced the dataset to half its original size and repeated
training for all network variants. The results (Table IV) show
that while larger models benefit from MoE with sufficient data,
their performance deteriorates rapidly when data is limited.
In contrast, single-network baselines are more robust under
constrained conditions.
These results suggest MoE strategies like separated learning
are effective only when each expert has access to enough data.
With smaller datasets, the per-expert data becomes too sparse
to support reliable learning. As expected, larger networks also
require proportionally more data to reach their full potential.
D. Beyond Chess (Q3).
M2CTS can outperform MCTS in Pommerman. To test
whether the benefits of modular, phase-aware decision-making
generalize beyond turn-based board games like chess, we
evaluate M2CTS in the Pommerman environment Resnick
et al. [2018]. Pommerman is a real-time, multi-agent environment inspired by the classic game Bomberman. It features
partially observable, dynamic interactions in an 11×11 grid
world where agents must place bombs to destroy boxes, collect
power-ups, and eliminate opponents. This setting provides a
useful testbed for studying search based algorithms under

Fig. 10: Exemplary game position of the Pommerman Resnick
et al. [2018] environment. The goal is to defeat other players
by placing bombs, destroying boxes and collecting power-ups.

complex multiplayer conditions. An example game state is
shown in Fig. 10. We trained small-scale RISEv3.3 networks
(one base channel, four expanded channels, two residual
blocks) using separated learning for five epochs. Training
data was generated via self-play among simple heuristicbased agents, simulating a low-resource but diverse gameplay
scenario. The purpose of this setup was to test whether phaseaware specialization could still offer a benefit when data and
model capacity are highly constrained.
To adapt M2CTS to this setting, we defined three different
heuristics which we used for game-phase separation in Pommerman.
1) S TEPS: Divides the game based on time progression
(early, mid, late based on number of actions taken).


## Page 8

8

Testset Loss
Middlegame
Endgame

Approach

Expert Model

MCTS

-

0.9269

1.5043

1.3523

1.2897

M2CTS

Opening
Middlegame
Endgame
Mixture

0.9169
1.6064
2.0097
0.9169

2.4030
1.4371
1.6605
1.4371

3.2433
1.5494
1.2594
1.2594

2.2587
1.5260
1.6293
1.2245

Opening

No-Phases

TABLE II: M2CTS reduces overall loss in chess using game phase specific experts. This table provides a comprehensive
overview of the loss values for each expert’s final model across different approaches. Performance is evaluated over four
different test sets: opening, middlegame, endgame, and no-phases. In addition to the individual expert losses, we include the
loss for the resulting mixture model that includes all three experts. This mixture model determines the appropriate expert based
on the phase of the current position in the test set. The most effective model within each learning process for each test set is
highlighted in bold.

Evaluations per Turn (Nodes/Time)
ClassicAra 1.0.4 (CA) Stockfish 16.1

CA w. M2CTS
CA w. MCTS
vs. Stockfish 16.1

3200 nodes
3200 nodes
3200 nodes
3200 nodes
3200 nodes

3200 nodes
4000 nodes
5000 nodes
6400 nodes
12800 nodes

90 ± 19.62 •
19 ± 18.40 •
−39 ± 18.30 •
−108 ± 18.41 •
−253 ± 21.65 •

−35 ± 18.46
−76 ± 18.85
−129 ± 19.40
−214 ± 20.67
−356 ± 26.65

500 ms
1000 ms

100 ms
100 ms

−144 ± 16.50 •
−95 ± 15.60 •

−281 ± 21.00
−175 ± 18.00

TABLE III: M2CTS performs better (•) than MCTS against Stockfish. This table illustrates the outcomes of our M2CTS
framework versus the baseline MCTS in an indirect competition of 1000 games, emphasizing M2CTS’s significant improvement.
Despite not yet surpassing Stockfish, our results demonstrate M2CTS’s consistent superiority over the baseline approach.
Elo Difference between MoE and MCTS
Dataset
KingBase Lite 2019 (full)
KingBase Lite 2019 (half-sized)

RISEv3.3

Network
AlphaVile-Tiny

AlphaVile-Small

117.2 ± 20.8 •
-109.5 ± 20.8

35.9 ± 19.7 •
-144.7 ± 21.5

45.1 ± 19.3 •
-139.0 ± 21.1

TABLE IV: M2CTS with seperated learning improves with larger dataset size. Models were trained both on the full KingBase
Lite 2019 dataset and a half-sized KingBase Lite 2019 subset. Next, the M2CTS version of each model played against the
standard MCTS version using 800 nodes per move. M2CTS performs better (•) than standard MCTS when the models were
trained on the larger dataset.

2) M IXEDNESS: Measures the manhatten distance to the
next opponent and seperates the game phases depending
on their proximity.
3) L IVING O PPONENT C OUNT: Segments the game by
the number of opponents still alive, reflecting strategic
shifts in threat level and exploration focus.

to complex, multi-agent environments—provided that phase
definitions reflect meaningful transitions in game dynamics.
Even with small models and limited data, separating learning by coarse but meaningful gameplay structures can yield
measurable performance benefits.
IV. R ELATED W ORK

Each variant was evaluated in the ”free-for-all” (FFA) mode,
where our M2CTS agent played against three heuristic-based
opponents. As shown in Fig. 9, M2CTS achieved higher win
rates in two out of the three configurations, with improvements
ranging from 5% to 11% over the baseline MCTS agent using
a single network. The best-performing variants were S TEPS
and M IXEDNESS, which implicitly captured meaningful strategic transitions. In contrast, the L IVING O PPONENT C OUNT
heuristic led to unstable phase transitions and inconsistent
improvements, likely due to its delayed responsiveness and
limited granularity during fast-paced gameplay.
These findings highlight that phase-aware modularity is
not confined to structured games like chess, but can extend

Our work brings together advances in MoE models, RL
and MCTS, applying them to the structured and well-studied
domain of chess. While MoE has gained significant traction
in large-scale language models [Shazeer et al., 2017, Fedus
et al., 2022, Jiang et al., 2024], its integration into search-based
decision-making frameworks such as AlphaZero [Silver et al.,
2018] remains underexplored. To our knowledge, this work
is the first to combine MoE with MCTS in a fully modular,
phase-aware framework for strategic games. In the context of
games, MoE has been successfully applied to complex environments like Settlers of Catan [Dobre and Lascarides, 2017a],
where expert models were trained on heterogeneous datasets
to capture different game conditions. In chess, McIlroy-Young


## Page 9

9

et al. [2022] explored personalized MoE models, fine-tuned
to the playing styles of individual human players. These
studies highlight the flexibility of MoE in modeling specialized
behaviors and adapting to diverse strategic contexts.
Our work is also informed by the long-term evolution
of chess engines. The transition from handcrafted heuristics
to deep neural networks—exemplified by AlphaZero [Silver et al., 2018] and NNUE-augmented Stockfish [Nasu,
2018]—has yielded strong performance gains, though often at
the cost of transparency and alignment with traditional human
strategies [Pálsson and Björnsson, 2023, McGrath et al., 2022].
Integrating game-phase definitions, a long-standing concept in
human chess understanding, has been explored in earlier RLbased engines as well [Block et al., 2008].
Our staged learning strategy is inspired by the principles
from curriculum learning [Bengio et al., 2009] and task decomposition [Andreas et al., 2017], where complex behaviors
are learned through progressive specialization and structured
modularity.
V. D ISCUSSION
This work demonstrates that aligning model structure with
domain-specific temporal progression—through phase-aware
experts and modular search—can improve the performance in
strategic environments like chess. The success of separated
learning in supervised settings underscores the value of architectural simplicity when data is plentiful and task boundaries
are well-defined. Conversely, staged learning offers benefits
in reinforcement learning, where early generalization supports
more stable exploration. Our results also highlight that not
all forms of decomposition are equally beneficial. Expert
effectiveness varies by phase, and naive gating strategies based
solely on time steps fall short of domain-informed alternatives.
This suggests that modular designs are most effective when
they respect underlying task structure, rather than assuming uniform segmentation. While M2CTS is designed for
chess, our Pommerman results suggest broader applicability
to multi-agent, partially observable domains—provided that
phase transitions reflect meaningful shifts in strategy or game
dynamics. The framework offers a path toward integrating
learned specialization with planning and suggests that modularity can complement search even under tight capacity and
data constraints.
Overall, M2CTS contributes to a growing line of work
exploring how modular learning can bring structure and
adaptability into decision-making systems—bridging the gap
between end-to-end learning and classical notions of phaseaware, human-aligned reasoning.

untested. Finally, our hand-crafted gating relies on domainspecific phase definitions, limiting generalization to domains
without similar structures.
VI. C ONCLUSION AND F UTURE W ORK
This work introduces M2CTS, a modular framework that
integrates Mixture-of-Experts into MCTS, guided by phasespecific expert models. In chess, M2CTS achieves up to +122
Elo over baseline MCTS, with consistent gains in the middlegame and endgame. The framework is robust across batch
sizes and generalizes to other domains, such as Pommerman.
While performance in the opening phase was less pronounced,
this points to opportunities for improvement in early-game
modeling and data representation. M2CTS, based on models
trained on human expert data, does not yet surpass state-ofthe-art engines like Stockfish, but it provides a compelling step
towards modular and phase-aware decision systems. Future
work includes developing a learnable gating network to replace
static phase definitions, enabling adaptive expert selection
without manual tuning. Additionally, evaluating transfer to
other games like Go could further test the framework’s generality. Our results suggest that when strategic substructures
can be meaningfully segmented, modular MoE models offer a
promising approach to combining search with specialization.
Broader Impact.
This research demonstrates the value of modular architectures in decision-making systems, particularly where domain
structure can guide specialization. By combining MoE and
MCTS in a principled way, we show how learned specialization can improve performance in complex environments. The
ideas explored here may influence the design of efficient AI
systems in other strategic domains beyond games.
VII. E THICS S TATEMENT
Throughout the study, ethical guidelines were strictly adhered, ensuring the respectful use of data of any entities
involved, like the usage of the KingBase Lite 2019 chess
dataset, a collection of chess games played by human players,
for the purpose of training and evaluating artificial intelligence models. We acknowledge the potential for biases in
the dataset, such as variations in time periods, regions, or
player demographics, however were not able to discover any
in our research. We provide algorithm and models to make our
results reproducible and transparent. We also encourage other
researchers to use our framework in their work.
ACKNOWLEDGEMENTS

Limitations
While M2CTS improves performance, it has practical limitations. MoE models can overfit when data is limited, especially as each expert sees only a subset. Our method also
increases memory usage since all experts are loaded during
search—manageable at our scale but potentially costly with
larger models. Though our majority-voting mechanism scales
well up to batch sizes of 64, its performance beyond that is

We thank all our colleagues and students for their insights
and help with this work. We also acknowledge the use of
ChatGPT and deepl write for reformularting parts of the paper.
This work was partially funded by the Hessian Ministry of
Science and the Arts (HMWK) through the cluster project
“The Third Wave of Artificial Intelligence – 3AI”.


## Page 10

10

R EFERENCES
Atish Agarwala, Abhimanyu Das, Brendan Juba, Rina Panigrahy, Vatsal Sharan, Xin Wang, and Qiuyi Zhang. One
network fits all? modular versus monolithic task formulations in neural networks. In 9th International Conference
on Learning Representations, ICLR 2021, Virtual Event,
Austria, May 3-7, 2021, 2021.
Jacob Andreas, Dan Klein, and Sergey Levine. Modular
multitask reinforcement learning with policy sketches. In
Proceedings of the 34th International Conference on Machine Learning (ICML), 2017.
Yoshua Bengio, Jérôme Louradour, Ronan Collobert, and
Jason Weston. Curriculum learning. In Proceedings of the
26th annual international conference on machine learning
(ICML), 2009.
Marco Block, Maro Bader, Ernesto Tapia, Marte Ramı́rez,
Ketill Gunnarsson, Erik Cuevas, Daniel Zaldivar, and Ral
Rojas. Using reinforcement learning in chess engines.
Research in Computing Science, 2008.
Rémi Coulom. Efficient selectivity and backup operators in
monte-carlo tree search. 2006.
Johannes Czech, Moritz Willig, Alena Beyer, Kristian Kersting, and Johannes Fürnkranz. Learning to play the chess
variant crazyhouse above world champion level with deep
neural networks and human data. Frontiers Artif. Intell.,
2020.
Johannes Czech, Jannis Blüml, Kristian Kersting, and Hedinn
Steingrimsson. Representation matters for mastering chess:
Improved feature representation in alphazero outperforms
switching to transformers. In Frontiers in Artificial Intelligence and Applications, Volume 392: ECAI 2024, 2024.
Mihai Sorin Dobre and Alex Lascarides. Combining a mixture
of experts with transfer learning in complex games. In AAAI
Spring Symposia, 2017a.
Mihai Sorin Dobre and Alex Lascarides. Combining a mixture
of experts with transfer learning in complex games. In AAAI
Spring Symposium, 2017b.
William Fedus, Barret Zoph, and Noam Shazeer. Switch
transformers: Scaling to trillion parameter models with
simple and efficient sparsity. 2022.
Andrew Howard, Mark Sandler, Grace Chu, Liang-Chieh
Chen, Bo Chen, Mingxing Tan, Weijun Wang, Yukun Zhu,
Ruoming Pang, Vijay Vasudevan, et al. Searching for
mobilenetv3. In Proceedings of the IEEE/CVF international
conference on computer vision, 2019.
Robert A. Jacobs, Michael I. Jordan, Steven J. Nowlan, and
Geoffrey E. Hinton. Adaptive mixtures of local experts.
Neural Comput., 1991.
Albert Q. Jiang, Alexandre Sablayrolles, Antoine Roux, Arthur
Mensch, Blanche Savary, Chris Bamford, Devendra Singh
Chaplot, Diego de las Casas, Emma Bou Hanna, Florian
Bressand, Gianna Lengyel, Guillaume Bour, Guillaume
Lample, Lélio Renard Lavaud, Lucile Saulnier, MarieAnne Lachaux, Pierre Stock, Sandeep Subramanian, Sophia
Yang, Szymon Antoniak, Teven Le Scao, Théophile Gervet,
Thibaut Lavril, Thomas Wang, Timothée Lacroix, and
William El Sayed. Mixtral of experts, 2024.

Levente Kocsis and Csaba Szepesvári. Bandit based montecarlo planning. In ECML, 2006.
Thomas McGrath, Andrei Kapishnikov, Nenad Tomašev,
Adam Pearce, Martin Wattenberg, Demis Hassabis, Been
Kim, Ulrich Paquet, and Vladimir Kramnik. Acquisition of
chess knowledge in alphazero. Proceedings of the National
Academy of Sciences, 2022.
Reid McIlroy-Young, Siddhartha Sen, Jon M. Kleinberg, and
Ashton Anderson. Aligning superhuman AI with human
behavior: Chess as a model system. In KDD ’20: The 26th
ACM SIGKDD Conference on Knowledge Discovery and
Data Mining, 2020.
Reid McIlroy-Young, Russell Wang, Siddhartha Sen, Jon M.
Kleinberg, and Ashton Anderson. Learning models of
individual behavior in chess. In KDD ’22: The 28th ACM
SIGKDD Conference on Knowledge Discovery and Data
Mining, Washington, DC, USA, August 14 - 18, 2022, 2022.
Yu Nasu. Efficiently updatable neural-network-based evaluation functions for computer shogi. The 28th World
Computer Shogi Championship Appeal Document, 2018.
Adhalsteinn Pálsson and Yngvi Björnsson. Unveiling concepts
learned by a world-class chess-playing agent. In Proceedings of the Thirty-Second International Joint Conference on
Artificial Intelligence, 2023.
Cinjon Resnick, Wes Eldridge, David Ha, Denny Britz, Jakob
Foerster, Julian Togelius, Kyunghyun Cho, and Joan Bruna.
Pommerman: A multi-agent playground, 2018.
Julian Schrittwieser, Ioannis Antonoglou, Thomas Hubert,
Karen Simonyan, Laurent Sifre, Simon Schmitt, Arthur
Guez, Edward Lockhart, Demis Hassabis, Thore Graepel,
Timothy P. Lillicrap, and David Silver. Mastering atari, go,
chess and shogi by planning with a learned model. Nat.,
2020.
Noam Shazeer, Azalia Mirhoseini, Krzysztof Maziarz, Andy
Davis, Quoc V. Le, Geoffrey E. Hinton, and Jeff Dean.
Outrageously large neural networks: The sparsely-gated
mixture-of-experts layer. In ICLR (Poster), 2017.
David Silver, Thomas Hubert, Julian Schrittwieser, Ioannis
Antonoglou, Matthew Lai, Arthur Guez, Marc Lanctot,
Laurent Sifre, Dharshan Kumaran, Thore Graepel, Timothy
Lillicrap, Karen Simonyan, and Demis Hassabis. A general
reinforcement learning algorithm that masters chess, shogi,
and go through self-play. Science, 2018.
Qilong Wang, Banggu Wu, Pengfei Zhu, Peihua Li, Wangmeng Zuo, and Qinghua Hu. Eca-net: Efficient channel
attention for deep convolutional neural networks. In Proceedings of the IEEE/CVF conference on computer vision
and pattern recognition, 2020.
Shuang Yang and Antony Browne. Neural network ensembles:
combining multiple models for enhanced performance using
a multistage approach. Expert Syst. J. Knowl. Eng., 2004.


## Page 11

11

VIII. DATA AVAILABILITY S TATEMENT
All data and code, needed to reproduce our supervised learning chess experiments, can be found online. The KingBase
Lite 2019 dataset can be downloaded from https://archive.org/
details/KingBaseLite2019. To recreate our dataset split, use
the code provided by us in https://anonymous.4open.science/
r/CrazyAra-3F10, following the instructions in the ReadMe
file. To test our approach, we provide some models used in
this paper anonymized4 . These models will be published after
acceptance.
IX. L ICHESS GAME PHASE DEFINITIONS
Lichess is an open-source chess server for online play,
study, and analysis. State-of-the-art chess engines power
their analysis section, which is why players of all skill
levels, from beginner to master, use them on a daily basis.
Submitting a game for engine analysis results in getting a
report of the game development, including a separation of
the game in the three typical phases to teach people where
they went wrong and how they could improve. The site uses
a more sophisticated system to determine game phases by
incorporating several transition criteria.
Endgame definition. According to the Lichess
implementation, a position belongs to the endgame if
the total count of major and minor pieces (queens, rooks,
bishops, and knights) is less than or equal to 6. Note that
while this resembles a material count criterion, it does not
use different relative values for the pieces and instead values
them all equally as 1. A potential reason for this approach
could be that the complexity of a position is not tied to the
relative value of its pieces but rather to their total amount.
Furthermore, the pawn count is irrelevant to the decision.
Middlegame definition. A position counts towards the
middlegame if it does not qualify as an endgame position
and if one of the following three criteria is fulfilled. The
number of major and minor pieces is less than or equal to
10, the backrank of at least one player is sparse, or the total
mixedness score of the position is bigger than 150. Here,
backrank sparseness is defined as having less than four total
pieces on rank 1 (for white) or 8 (for black), including the
king. The mixedness score describes how close black and
white pieces are to each other. It is calculated by going
through all two by two squares of the chess board, starting
from the square a1, b1, a2, b2 and ending at the square g7,
h7, g8, h8. For each of those two by two squares, we count
the number of black and white pieces inside it and assign a
score based on the result and the square’s location. We then
sum up all square scores to get the final mixedness score of
a position. The exact implementation can be found in the
Lichess repository5 .
4 https://drive.google.com/drive/folders/1d8CoQBieNqeEomhbYfI
TifZUbCFyS3O?usp=sharing, accessed 2024-05-22
5 https://github.com/lichess-org/scalachess/blob/master/core/src/main/scala/
Divider.scala, accessed 2024-05-22

Opening definition. All remaining positions are classified
as opening positions.
Using the previously described phase definitions may lead to
transitions to previous phases (e.g., going back to the opening
because the mixedness score has increased again). Therefore,
to do a strict separation into three sections, Lichess forbids
such transitions and only allows transitions to later phases.
A. Resulting Dataset Statistics
After defining the game phases as in Section IX, we examine
the distributions of input and output in the resulting datasets
for each phase.
Figure 16 shows the distribution of game outcomes in our
training set. Every game contributes to the opening phase data,
with 34.42% games won by White, 40.36% draws, and 25.22%
Black wins. Notably, games extending into the middlegame
and endgame phases have a lower draw rate (38.51% and
36.09%, respectively) and a higher rate of decisive outcomes.
Figure 15 illustrates the distribution of game phases. While
96.81% of the games reach the middlegame, only 67.85%
reach the endgame. Nevertheless, the number of endgame positions (31.63%) exceeds that of openings (28.67%), because
endgames tend to last longer.
Table VI gives a comprehensive overview of our datasets,
the full dataset contains 1,112,647 games and 91,413,951 positions. Table VII summarizes the number of games contributing
to each phase, highlighting the variance in phase coverage.
X. E LO R ATINGS
The Elo rating system, invented by Arpad Elo, is used to
measure relative skill differences between players of a game.
Everyone starts with the same arbitrary starting value, and the
ratings are adjusted from that point on based on the outcome
of finished games. Winning games increases the Elo rating,
while losing decreases it. Using the rating of two players A
and B, it is possible to calculate the expected score of player
A (and player B by replacing RB − RA with RA − RB ):
EA =

1
.
1 + 10(RB −RA )/400

(3)


## Page 12

12

Dataset/Phase

No-Phases

Opening

Midgame

Endgame

Train Chess
Val Chess
Test Chess

91,413,951
79,042
85,114

26,212,273
24,566
24,938

36,287,651
29,333
31,364

28,914,027
25,143
28,812

TABLE V: Overview of dataset sizes by phase, showing the number of positions.
Dataset/Phase

Months

Train Chess
Val Chess
Test Chess

2000-01 - 2018-12 (excluding val and test)
2012-09
2017-05

TABLE VI: Overview of dataset sizes by games played in which months.
Dataset/Phase

No-Phases

Opening

Midgame

Endgame

Train Chess

1,112,647

1,112,647

1,077,136

754,899

1.0
0.8

250

0.6

200

Mixedness

Chance of backrank sparseness

TABLE VII: Number of games contributing to each phase dataset, indicating phase coverage.

0.4
0.2

100

0.0
0

10

20

Move

30

40

50

50

5

Fig. 11: The percentage of positions with
a sparse backrank by move number. The
data is based on all positions of the chess
test set.
midgame start
endgame start

140

Move

80
60
40
20
0

10

20

Move

30

40

50

Fig. 12: The distribution of starting moves
of each phase aggregated by move number. The average starting moves of the
middlegame (11.89 with an std of 2.966)
and the endgame (29.15 with an std of
7.441) are added as vertical lines. The data
is based on all games of the chess test set.

Major and minor pieces left

14

100

Games

10 15 20 25 30 35 40 45 50 55

Fig. 13: The mixedness scores (according
to the definition in Section IX) of chess
game aggregated by move number. The
data is based on all positions of the chess
test set.

120

0

150

12
10
8
6
4
2
0
5

10 15 20 25 30 35 40 45 50 55

Move

Fig. 14: The average number of major
and minor pieces left aggregated by move
number. The data is based on all positions
of the chess test set.


## Page 13

13

1e6

100.0%

1e7
96.81%

1.0

3.0
67.85%

Positions

Games

0.8
0.6
0.4

2.5

31.63%

28.67%

2.0
1.5
1.0

0.2
0.0

39.7%

3.5

0.5
opening

midgame
(a) Games by phase

endgame

0.0

opening

midgame

endgame

(b) Positions by phase

Fig. 15: Distribution of games and positions across phases in the chess training set.


## Page 14

14

0.40

opening games
midgame games
endgame games

0.35
0.30
0.25
0.20
0.15
0.10
0.05
0.00

White win

Draw

Black win

Fig. 16: Game result distributions in the chess training set,
calculated for games reaching each phase.


## Page 15

15

XI. S AMPLE WEIGHTS FOR THE W EIGHTED L EARNING
A PPROACH
We carry out experiments for two different a values (a ∈
{4, 10}) to see whether a big weight difference (more expert
specialization) or a small weight difference (more expert
similarity) leads to better overall performance. The values
of the resulting normalized sample weights can be found in
Table VIII.
XII. E XTENDED E XPERIMENTAL S ETUP
A. Datasets
The KingBase Lite 2019 dataset is a comprehensive collection of chess games, renowned for featuring high-quality
matches played by grandmasters and skilled players. Typically
provided in Portable Game Notation (PGN) format, it encompasses detailed information on moves, players, dates, and
tournament specifics. Widely employed in computer chess research, machine learning, and artificial intelligence, the dataset
is valued for studying advanced chess strategies, training and
testing chess engines, and analyzing player performance.
Our chess datasets are built based on the Kingbase Lite
2019 database. This database includes over one million chess
games from players rated at least 2200 Elo. We filter out all
games shorter than five moves in total as these games are either
quickly arranged draws or errors in the database and, therefore,
unreliable sources. In order to create the training and evaluation data for our experiments, we build four datasets. The first
dataset, which we will refer to as ”no-phases”, contains all
positions left after filtering the database as described above.
For the remaining three datasets (”opening”, ”midgame” and
”endgame”), we strictly split the database into one part for
each of the three phases. This splitting is carried out by
going through every game in the dataset and removing all
board positions that do not belong to the phase for which we
are currently preparing the dataset. This procedure leads to
some games being completely excluded for a specific part if
they contain no position of the particular phase. For example,
about 32 percent of games ended before the endgame began,
therefore contributing no position for the endgame dataset.
B. Neural Network Architecture and Input Representation
Since our approach is based on and compared to the CrazyAra approach, by Czech et al. [2020], we use the same model
architecture called RISE in its current version (RISEv3.3).
This architecture is in turn an improved ResNet architecture,
how they were used in AlphaZero. More information about
the architecture can be found in Fig. 17. As loss function we
used

Similar to AlphaZero [Silver et al., 2018] or CrazyAra
[Czech et al., 2020], we represent the game state in the form
of a stack of so-called levels or planes. The complete stack of
planes can be found in Table IX and is taken from Czech et al.
[2024]. Each layer or plane represents a channel describing
one of the input features in the current state. Each plane is
encoded as a map with 8 × 8 bits. We hereby distinguish
between two types of planes, bool and int. In a bool plane each
bit is representing a different field of a chessboard, e.g., if a
pawn is placed on this field. In some cases, like repetitions,
a single information is stored in a plane, in these cases all
bits of the plane show the same information. In Table IX
this is marked with ∗. Integer or int planes have the same
functionality but instead of 0 and 1, they store integer, like
how many pawns are left on the board. The output of our
network, also follows Silver et al. [2018] and is described as
the expected utility of the game position, represented by a
numeric value in the range of [−1, 1], often called value, and
a distribution over all possible actions, called policy π.
C. Reproducibility and Hyperparameters
The list of hyperparameters can be seen in Table X and
the schedules for learning rate and momentum are depicted
in Fig. 18. An exemplary command for running cutechess6
matches with all used parameters can be found in Figure 19.
In order to provide a diversified playing ground, we make use
of an opening suite7 featuring positions appearing after the first
several moves have already been played. These positions are
intentionally chosen in a way that each position is imbalanced,
with a slight edge for either side to reduce the amount of
resulting draws. For each match, we randomly sample 500
opening positions from this opening suite and let our agents
play against each other starting from there. In order to take the
imbalances of the positions into account, we use each starting
position twice so that each agent is playing once as white
and once as black. Due to the high computational costs of
training, we do not provide any hyperparameter optimization
and instead took the proposed settings by Czech et al. [2020].
Ensuring reproducibility is paramount in scientific research, as
it establishes the foundation for the reliability and credibility
of study findings. For this, we provide an anonymous version
of our code, with a short manual how to run the code in the
ReadMe as well as our trained models used in the experimental
section. The experiments were run on a setup, described in
Table XIII, using the NVIDIA GPU Cloud (NGC) docker
container for pytorch8 . As stated before, all needed data is
openly available.

⊤
2
2
ℓ = −α(WDL⊤
t log WDLp ) − π log p + β(plyt − plyp ) + c∥θ∥2
(4)

introduced in the work of Czech et al. [2024]. Within the approach our MCTS implementation follows the work by Kocsis
and Szepesvári [2006], Coulom [2006] with the adaptations,
done by Silver et al. [2018], e.g., using the PUCT formula
instead of UCT.

6 For detailed information about the cutchess-cli https://manpages.ubuntu.
com/manpages/xenial/en/man6/cutechess-cli.6.html, accessed 2024-05-22
7 https://raw.githubusercontent.com/ianfab/books/master/chess.epd, accessed
2024-05-22
8 https://catalog.ngc.nvidia.com/orgs/nvidia/containers/pytorch,
accessed
2024-05-22


## Page 16

16

a
4

10

Expert Main Phase

wmain

wother

wopening

wmidgame

wendgame

opening
midgame
endgame
opening
midgame
endgame

2
2
2
2.5
2.5
2.5

0.5
0.5
0.5
0.25
0.25
0.25

2
0.5
0.5
2.5
0.25
0.25

0.5
2
0.5
0.25
2.5
0.25

0.5
0.5
2
0.25
0.25
2.5

TABLE VIII: Sample weights for the Weighted Learning Approach

Planes

Type

Comment

P1 pieces
P2 pieces
Repetitions*
En-passant square
P1 castling*
P2 castling*
No-progress count*
Last Moves
is960*
P1 pieces
P2 pieces
Checkerboard
P1 Material difference*
Opposite color bishops*
Checkers
P1 material count*

Feature

6
6
2
1
2
2
1
16
1
1
1
1
5
1
1
5

bool
bool
bool
bool
bool
bool
int
bool
bool
bool
bool
bool
int
bool
bool
int

order: {PAWN, KNIGHT, BISHOP, ROOK, QUEEN, KING}
order: {PAWN, KNIGHT, BISHOP, ROOK, QUEEN, KING}
how often the board positions has occurred
the square where en-passant capture is possible
binary plane, order: {KING_SIDE, QUEEN_SIDE}
binary plane, order: {KING_SIDE, QUEEN_SIDE}
sets the no progress counter (FEN halfmove clock)
origin and target squares of the last eight moves
if the 960 variant is active
grouped mask of all P1 pieces
grouped mask of all P2 pieces
chess board pattern
order: {PAWN, KNIGHT, BISHOP, ROOK, QUEEN}
if they are only two bishops of opposite color
all pieces giving check
order: {PAWN, KNIGHT, BISHOP, ROOK, QUEEN}

Total

52

TABLE IX: Input representation, taken from Czech et al. [2024]. Features are encoded as binary maps, and specific features
are indicated with ∗ as single values applied across the entire 8 × 8 plane. ∗ represent scalar planes only saving one value
over all 64 bits of the plane. The historical context is captured as a trajectory spanning the last eight moves. Overall the input
representation consists of 52 planes.

Hyperparameter

Value

Hyperparameter

Value

max learning rate
min learning rate
batch size
max momentum
min momentum
epochs
optimizer
weight decay (wd)
seed

0.14
0.00001
2048
0.95
0.8
7
NAG
0.0001
9

value loss factor
policy loss factor
wdl loss factor
plys to end loss factor
stochastic depth probability
pytorch version
spike thresh
dropout rate
sparse policy label

0.01
0.988
0.01
0.002
0.05
1.12.0
1.5
0.0
True

TABLE X: Hyperparameter configuration for experimental settings using supervised learning. This table provides a comprehensive overview of the essential hyperparameters utilized in our experimental design.

Hyperparameter

Value

Hyperparameter

Value

max learning rate
min learning rate
batch size
max momentum
min momentum
epochs
optimizer
weight decay (wd)
seed

0.05
0.000005
512
0.95
0.8
1
NAG
0.0001
1,2,3

value loss factor
policy loss factor
wdl loss factor
plys to end loss factor
stochastic depth probability
pytorch version
spike thresh
dropout rate
sparse policy label

0.499
0.499
0.499
0.002
0.05
1.12.0
1.5
0.0
False

TABLE XI: Hyperparameter configuration for the reinforcement learning setup. Changes compared to the supervised learning
setup are marked in bold.


## Page 17

17

Hyperparameter

Value

Hyperparameter

Value

batch size
temperature
temperature moves
reuse search tree
new training samples before update
number samples from replay memory for update

8
0.8
15
False
819200
4096000

dirichlet α
dirichlet ϵ
nodes
number neural network updates
replay memory fraction for selection

0.3
0.25
800
10
0.05

TABLE XII: Hyperparameter generation settings for the reinforcement learning setup.

Hardware/Software
GPU
NGC Container
GPU-Driver
CPU
Operating System
CrazyAra
Backend

Description
8 × NVIDIA® Tesla V100
pytorch:22.05
CUDA 11.4
Dual Intel Xeon Platinum 8168
Ubuntu 20.04 LTS
Release 1.0.4
TensorRT-8.4.1

TABLE XIII: Hard- and software configuration for our experimental section.


## Page 18

18

Input tensor (1, 52, 8, 8)

Stem
Conv2d, 3x3, 256

Batchnorm2d

ReLU

Efficient Channel
Attention
Global Average Pooling

Conv1d, 1x5, 224 + 32 i

Efficient
Channel
Attention
Blocks for I
in {5, 8, 12,
13, 14}

Hard Sigmoid

Reshape

x
MobileBottleneck Residual Block
Conv2d, 1x1, 224 + 32 i

Batchnorm2d

ReLU

depthwise Conv2d, 3x3 or
5x5, 224 + 32 i

15x
Mobile
Bottleneck
Residual
Block

5x5 for i in {7, 11,
12, 13} else 3x3

Batchnorm2d

ReLU

Conv2d, 1x1, 256

Batchnorm2d

+

Policy Head

Value Head
Conv2d, 1x1, 8

Conv2d, 3x3, 256

Batchnorm2d

Batchnorm2d

ReLU

ReLU

Flatten

Conv2d, 3x3, 76

FullyConnected, 256

Flatten

ReLU
Policy output tensor
(1, 4864)

FullyConnected, 1

FullyConnected, 3

Sigmoid

Softmax

Plys to end output tensor
(1, 1)

WDL output tensor
(1, 3)

FullyConnected, 8

ReLU

Value output tensor
(1, 1)

Fig. 17: RISEv3.3 architecture design. The architecture comprises of 15 Mobile Bottleneck Residual Blocks Howard et al.
[2019] of which 5 Blocks are preceeded by an Efficient
Channel Attention Block Wang et al. [2020]. Finally, the
output of the model is processed using a value and policy
head.


## Page 19

19

0.14

0.94
0.92

0.10

Momentum

Learning Rate

0.12
0.08
0.06
0.04

0.90
0.88
0.86
0.84

0.02

0.82

0.00
0

25

50

75

100

Iteration

(a) Learning rate schedule

125

150

175

0.80

0

25

50

75

100

Iteration

125

150

175

(b) Momentum schedule

Fig. 18: Learning rate and momentum schedules over the course of a training run of a single expert model.

./cutechess-cli -variant standard -openings file=chess.epd format=epd order=random
-pgnout /data/cutechess_res.pgn -resign movecount=5 score=600 -draw movenumber=30
movecount=4 score=20 -concurrency 1
-engine name=ClassicAra_correct_phases cmd=./ClassicAradir=˜/CrazyAra/engine/build
option.Model_Directory=/data/model/ClassicAra/chess/correct_phases proto=uci
-engine name=ClassicAra_no_phases cmd=./ClassicAra dir=˜/CrazyAra/engine/build
option.Model_Directory=/data/model/ClassicAra/chess/no_phases proto=uci
-each option.First_Device_ID=0 option.Batch_Size=64 option.Fixed_Movetime=0
tc=0/6000+0.1 option.Nodes=100 option.Simulations=200 option.Search_Type=mcts
-games 2 -rounds 500 -repeat
Fig. 19: Exemplary command for running a cutechess match between two approaches. The Batch Size is set to 1, 8, 16, 32,
and 64. The Nodes parameter (values of 0, 100, 200, 400, 800, 1600, 3200) limits the number of nodes that the MCTS can visit
per move during its search. The Simulations parameter describes the number of simulations per move and is set to double the
Nodes value. When the Nodes parameter is 0, we instead limit the extent of the search by a fixed move time in milliseconds
(Fixed Movetime values of 100, 200, 400, 800, 1600).


## Page 20

20

XIII. A DDITIONAL R ESULTS
In this section, we present supplementary findings and
extended analyses that complement and enrich the core results discussed in the paper, providing a more comprehensive
understanding of the investigated approach.
a) Training Process.: From Figure 20 until Figure 29
we show the training process of our three learning approaches
for all three experts on all four test sets (opening, midgame,
endgame and no phases). It can be seen that the experts
outperform other models in their designated phase.
b) Elo Development over Training.: Figures 4, 31 and 32
show the result of test matches between the model in training
and a baseline model for different restricting factors in the
search and evaluation of game states. On the left we used
the number of iterations, i.e., the number of explored nodes
within MCTS as restricting factor. On the right, instead of
restricting the search by the number of iterations, we chose
to restrict it, using a time limit, a common pratice in, e.g.,
computational chess. As baseline model in all these figures
the regular learning approach, i.e., the single model approach,
was taken.
c) Extension to Figure 6.: Since we did all our experiments using two restricting factors, i.e., using the number of
nodes and the move time as restrictions, we also evaluated
Fig. 6 twice. The evaluation, using time as the restricting
factor, can be found in Fig. 33.


## Page 21

21

Approach

Expert

Opening

Middlegame

Endgame

No-Phases

Regular Learning

-

0.9269

1.5043

1.3523

1.2897

Separated Learning

Opening
Middlegame
Endgame
Mixture

0.9169
1.6064
2.0097
0.9169

2.4030
1.4371
1.6605
1.4371

3.2433
1.5494
1.2594
1.2594

2.2587
1.5260
1.6293
1.2245

Staged Learning

Opening
Middlegame
Endgame
Mixture

0.8786
1.5966
2.0281
0.8786

1.8775
1.4437
1.6748
1.4437

2.5501
1.5293
1.2774
1.2774

1.8153
1.5203
1.6458
1.2218

Weighted Learning (a = 4)

Opening
Middlegame
Endgame
Mixture

0.8636
0.9661
0.9339
0.8636

1.5125
1.5055
1.5041
1.5055

1.3780
1.4207
1.2864
1.2864

1.2820
1.3248
1.2695
1.2433

Weighted Learning (a = 10)

Opening
Middlegame
Endgame
Mixture

0.8887
0.9955
1.0334
0.8887

1.6600
1.4834
1.5547
1.4834

1.5389
1.4470
1.3036
1.3036

1.3995
1.3346
1.3241
1.2483

TABLE XIV: MoE reduces overall loss in chess using game phase specific experts. This table provides a comprehensive
overview of the loss values for each expert’s final model across different approaches. Performance is evaluated over four
different test sets: opening, middlegame, endgame, and no-phases. In addition to the individual expert losses, we include the
loss for the resulting mixture model that includes all three experts. This mixture model determines the appropriate expert based
on the phase of the current position in the test set. The weighted learning approach was analyzed with different weighting
factors to emphasize the main phase over others. The table uses color coding for each column, ranging from high loss (red)
to low loss (blue). Bold text highlights the most effective model within each learning process for each test set, while the best
performing model in the no-phases test set is underlined, highlighting its overall superiority. This is a more detailed version
of Table II.

Batchsize

Separated Learning

Staged Learning

Weighted Learning
a=4

Weighted Learning
a = 10

1
8
16
32
64
Average

106.89±18.29
123.45±18.57
126.81±20.56
124.36±19.25
129.49±31.21
122.20±22.54

111.68±20.50
120.81±29.89
122.49±24.17
125.00±22.42
125.55±33.02
121.11±25.68

25.61±8.55
23.20±8.10
23.52±8.75
22.28±17.90
21.31±15.45
23.18±11.95

50.41±12.33
52.42±18.07
56.33±20.04
63.55±22.01
56.51±25.08
55.84±19.57

TABLE XV: M2CTS outperform our baseline “one-for-all” MCTS approach in direct comparison. This table presents the
relative Elo gains achieved by our different training approaches over our baseline model across different batch sizes. A higher
Elo value correspond to a higher difference in playing strength in favor of M2CTS over MCTS. The highest Elo gain is marked
bold. This is a more detailed version of Table I.


## Page 22

22

4.0
3.5

0.6

policy acc

3.0

loss

0.7

test opening
test midgame
test endgame
test no-phases
train no-phases

2.5
2.0
1.5

0.5
0.4
0.3
0.2

1.0
0.5

0

100

200

300

Iterations

400

0.1

500

0

100

(a) Loss

200

300

Iterations

400

500

(b) Policy Accuracy

Fig. 20: The loss (Fig. 20a) and policy accuracy (Fig. 20b) over the course of the training process for the Regular Learning
approach. The metrics were evaluated on the opening (blue), midgame (orange), endgame (green) and no-phases (black) test
set. The evaluation on the train set is shown in the background in gray. The values on the x-axis represent iterations, where
one iteration is defined as doing backpropagation on one batch of training data.

0.6

policy acc

4

loss

0.7

test opening
test midgame
test endgame
test no-phases
train opening

5

3
2

0.5
0.4
0.3
0.2

1
0

25

50

75

100

Iterations
(a) Loss

125

150

175

0.1

0

25

50

75

100

Iterations

125

150

175

(b) Policy Accuracy

Fig. 21: The opening expert’s loss (Fig. 21a) and policy accuracy (Fig. 21b) over the course of the training process for the
Separated Learning approach. The metrics were evaluated on the opening (blue), midgame (orange), endgame (green) and nophases (black) test set. The evaluation on the train set is shown in the background in gray. The values on the x-axis represent
iterations, where one iteration is defined as doing backpropagation on one batch of training data. The metric values of the final
model checkpoint of the Regular Learning approach are added as dashed reference lines (same colors represent the same test
set).


## Page 23

23

4.0
3.5

0.6

policy acc

3.0

loss

0.7

test opening
test midgame
test endgame
test no-phases
train midgame

2.5
2.0
1.5

0.4
0.3
0.2

1.0
0.5

0.5

0

25

50

75

0.1

100 125 150 175 200

Iterations

0

25

(a) Loss

50

75

100 125 150 175 200

Iterations

(b) Policy Accuracy

Fig. 22: The midgame expert’s loss (Fig. 22a) and policy accuracy (Fig. 22b) over the course of the training process for
the Separated Learning approach. The metrics were evaluated on the opening (blue), midgame (orange), endgame (green)
and no-phases (black) test set. The evaluation on the train set is shown in the background in gray. The values on the x-axis
represent iterations, where one iteration is defined as doing backpropagation on one batch of training data. The metric values
of the final model checkpoint of the Regular Learning approach are added as dashed reference lines (same colors represent
the same test set).

4.0
3.5

0.6

policy acc

loss

3.0
2.5
2.0
1.5

0.5
0.4
0.3
0.2

1.0
0.5

0.7

test opening
test midgame
test endgame
test no-phases
train endgame

0

25

50

75

100

Iterations
(a) Loss

125

150

175

0.1

0

25

50

75

100

Iterations

125

150

175

(b) Policy Accuracy

Fig. 23: The endgame expert’s loss (Fig. 23a) and policy accuracy (Fig. 23b) over the course of the training process for
the Separated Learning approach. The metrics were evaluated on the opening (blue), midgame (orange), endgame (green)
and no-phases (black) test set. The evaluation on the train set is shown in the background in gray. The values on the x-axis
represent iterations, where one iteration is defined as doing backpropagation on one batch of training data. The metric values
of the final model checkpoint of the Regular Learning approach are added as dashed reference lines (same colors represent
the same test set).


## Page 24

24

4.0
3.5

0.6

policy acc

3.0

loss

0.7

test opening
test midgame
test endgame
test no-phases
train

2.5
2.0
1.5

0.4
0.3
0.2

1.0
0.5

0.5

0

100

200

300

Iterations

400

0.1

500

0

100

(a) Loss

200

300

Iterations

400

500

(b) Policy Accuracy

Fig. 24: The opening expert’s loss (Fig. 25a) and policy accuracy (Fig. 25b) over the course of the training process for the
Staged Learning approach. The metrics were evaluated on the opening (blue), midgame (orange), endgame (green) and nophases (black) test set. The evaluation on the train set is shown in the background. The values on the x-axis represent iterations,
where one iteration is defined as doing backpropagation on one batch of training data. The vertical lines indicate the points
at which the training on a new dataset started (initialized with the parameters of the last model checkpoint of the previous
training stage).

4.0
3.5

0.6

policy acc

3.0

loss

0.7

test opening
test midgame
test endgame
test no-phases
train

2.5
2.0
1.5

0.4
0.3
0.2

1.0
0.5

0.5

0

100

200

300

Iterations

(a) Loss

400

500

0.1

0

100

200

300

Iterations

400

500

(b) Policy Accuracy

Fig. 25: The opening expert’s loss (Fig. 25a) and policy accuracy (Fig. 25b) over the course of the training process for the
Staged Learning approach. The metrics were evaluated on the opening (blue), midgame (orange), endgame (green) and nophases (black) test set. The evaluation on the train set is shown in the background. The values on the x-axis represent iterations,
where one iteration is defined as doing backpropagation on one batch of training data. The vertical lines indicate the points
at which the training on a new dataset started (initialized with the parameters of the last model checkpoint of the previous
training stage).


## Page 25

25

4.0
3.5

0.6

policy acc

loss

3.0
2.5
2.0
1.5

0.5
0.4
0.3
0.2

1.0
0.5

0.7

test opening
test midgame
test endgame
test no-phases
train

0

100

200

300

Iterations

(a) Loss

400

500

0.1

0

100

200

300

Iterations

400

500

(b) Policy Accuracy

Fig. 26: The endgame expert’s loss (Fig. 26a) and policy accuracy (Fig. 26b) over the course of the training process for
the Staged Learning approach. The metrics were evaluated on the opening (blue), midgame (orange), endgame (green) and
no-phases (black) test set. The evaluation on the train set is shown in the background. The values on the x-axis represent
iterations, where one iteration is defined as doing backpropagation on one batch of training data. The vertical lines indicate
the points at which the training on a new dataset started (initialized with the parameters of the last model checkpoint of the
previous training stage).


## Page 26

26

4.0
3.5

0.6

policy acc

3.0

loss

0.7

test opening
test midgame
test endgame
test no-phases
train no-phases (opening weighted)

2.5
2.0
1.5

0.4
0.3
0.2

1.0
0.5

0.5

0

100

200

300

Iterations

400

0.1

500

0

(a) Loss (a = 4)

4.0

2.5
2.0
1.5

400

500

400

500

0.6
0.5
0.4
0.3
0.2

1.0
0.5

300

Iterations

0.7

policy acc

loss

3.0

200

(b) Policy Accuracy (a = 4)

test opening
test midgame
test endgame
test no-phases
train no-phases (opening weighted)

3.5

100

0

100

200

300

Iterations

(c) Loss (a = 10)

400

500

0.1

0

100

200

300

Iterations

(d) Policy Accuracy (a = 10)

Fig. 27: The opening expert’s loss (Fig. 27a and Fig. 27c) and policy accuracy (Fig. 27b and Fig. 27d) over the course of the
training process for the Weighted Learning approach with different a values. The metrics were evaluated on the unweighted
opening (blue), midgame (orange), endgame (green) and no-phases (black) test set. The evaluation on the train set (weighted) is
shown in the background. The values on the x-axis represent iterations, where one iteration is defined as doing backpropagation
on one batch of training data. The metric values of the final model checkpoint of the Regular Learning approach are added as
dashed reference lines (same colors represent the same test set).


## Page 27

27

4.0
3.5

0.6

policy acc

3.0

loss

0.7

test opening
test midgame
test endgame
test no-phases
train no-phases (midgame weighted)

2.5
2.0
1.5

0.4
0.3
0.2

1.0
0.5

0.5

0

100

200

Iterations

300

0.1

400

0

(a) Loss (a = 4)

4.0

2.5
2.0
1.5

400

0.6
0.5
0.4
0.3
0.2

1.0
0.5

300

0.7

policy acc

loss

3.0

200

Iterations

(b) Policy Accuracy (a = 4)

test opening
test midgame
test endgame
test no-phases
train no-phases (midgame weighted)

3.5

100

0

100

200

300

Iterations

(c) Loss (a = 10)

400

500

0.1

0

100

200

300

Iterations

400

500

(d) Policy Accuracy (a = 10)

Fig. 28: The midgame expert’s loss (Fig. 28a and Fig. 28c) and policy accuracy (Fig. 28b and Fig. 28d) over the course of the
training process for the Weighted Learning approach with different a values. The metrics were evaluated on the unweighted
opening (blue), midgame (orange), endgame (green) and no-phases (black) test set. The evaluation on the train set (weighted) is
shown in the background. The values on the x-axis represent iterations, where one iteration is defined as doing backpropagation
on one batch of training data. The metric values of the final model checkpoint of the Regular Learning approach are added as
dashed reference lines (same colors represent the same test set).


## Page 28

28

4.0
3.5

0.6

policy acc

3.0

loss

0.7

test opening
test midgame
test endgame
test no-phases
train no-phases (endgame weighted)

2.5
2.0
1.5

0.4
0.3
0.2

1.0
0.5

0.5

0

100

200

300

Iterations

400

0.1

500

0

(a) Loss (a = 4)

4.0

2.5
2.0
1.5

400

500

0.6
0.5
0.4
0.3
0.2

1.0
0.5

300

Iterations

0.7

policy acc

loss

3.0

200

(b) Policy Accuracy (a = 4)

test opening
test midgame
test endgame
test no-phases
train no-phases (endgame weighted)

3.5

100

0

100

200

300

Iterations

(c) Loss (a = 10)

400

500

0.1

0

100

200

300

Iterations

400

500

(d) Policy Accuracy (a = 10)

Fig. 29: The endgame expert’s loss (Fig. 29a and Fig. 29c) and policy accuracy (Fig. 29b and 29d) over the course of the
training process for the Weighted Learning approach with different a values. The metrics were evaluated on the unweighted
opening (blue), midgame (orange), endgame (green) and no-phases (black) test set. The evaluation on the train set (weighted) is
shown in the background. The values on the x-axis represent iterations, where one iteration is defined as doing backpropagation
on one batch of training data. The metric values of the final model checkpoint of the Regular Learning approach are added as
dashed reference lines (same colors represent the same test set).


## Page 29

29

150

100
50

Batch Size: 1
Batch Size: 8
Batch Size: 16
Batch Size: 32
Batch Size: 64

0
0

500

1000

1500

2000

Number of Nodes

2500

Relative Elo

Relative Elo

150

100
50

Batch Size: 1
Batch Size: 8
Batch Size: 16
Batch Size: 32
Batch Size: 64

0

3000

200

(a) Elo gain by Nodes

400

600

800 1000 1200 1400 1600

Movetime [ms]

(b) Elo gain by move time

Fig. 30: Relative Elo gain of the Separated Learning approach for different batch sizes. Node values of 100, 200, 400, 800,
1600 and 3200 in Fig. 30a. Move time values of 100, 200, 400, 800 and 1600 in Fig. 30b

150

100
50

Batch Size: 1
Batch Size: 8
Batch Size: 16
Batch Size: 32
Batch Size: 64

0
0

500

1000

1500

2000

Number of Nodes

(a) Elo gain by Nodes

2500

3000

Relative Elo

Relative Elo

150

100
50

Batch Size: 1
Batch Size: 8
Batch Size: 16
Batch Size: 32
Batch Size: 64

0
200

400

600

800 1000 1200 1400 1600

Movetime [ms]

(b) Elo gain by move time

Fig. 31: Relative Elo gain of the Staged Learning approach for different batch sizes. Node values of 100, 200, 400, 800, 1600
and 3200 in Fig. 31a. Move time values of 100, 200, 400, 800 and 1600 in Fig. 31b


## Page 30

30

Relative Elo

150
100
50

Batch Size: 1
Batch Size: 8
Batch Size: 16
Batch Size: 32
Batch Size: 64

150

Relative Elo

Batch Size: 1
Batch Size: 8
Batch Size: 16
Batch Size: 32
Batch Size: 64

0

100
50
0

0

500

1000

1500

2000

Number of Nodes

2500

3000

200

(a) Elo gain by Nodes (a = 4)

800 1000 1200 1400 1600

Movetime [ms]

50
0

Batch Size: 1
Batch Size: 8
Batch Size: 16
Batch Size: 32
Batch Size: 64

150

Relative Elo

Relative Elo

100

600

(b) Elo gain by move time (a = 4)

Batch Size: 1
Batch Size: 8
Batch Size: 16
Batch Size: 32
Batch Size: 64

150

400

100
50
0

0

500

1000

1500

2000

Number of Nodes

(c) Elo gain by Nodes (a = 10)

2500

3000

200

400

600

800 1000 1200 1400 1600

Movetime [ms]

(d) Elo gain by move time (a = 10)

Fig. 32: Relative Elo gain of the Weighted Learning approach for different batch sizes and a values of 4 and 10. Node values
of 100, 200, 400, 800, 1600 and 3200 in Fig. 32a and Fig. 32c. Move time values of 100, 200, 400, 800 and 1600 in Fig. 32b
and 32d


## Page 31

31

120
100

Relative Elo

80
60
40
20
0
20
40

opening expert
midgame expert
endgame expert
200

400

600

800 1000 1200 1400 1600

Movetime [ms]

Fig. 33: Relative Elo gain of using only one specific phase
expert in the MCTS and using the baseline network for all
remaining predictions. The used experts are taken from the
separated learning approach for chess and the batch size was
set to 64 for all matches.
