## Page 1

I NTERESTINGNESS AS AN I NDUCTIVE H EURISTIC FOR
F UTURE C OMPRESSION P ROGRESS

arXiv:2605.14831v1 [cs.AI] 14 May 2026

Vincent Herrmann & Jürgen Schmidhuber
The Swiss AI Lab IDSIA/USI/SUPSI
Lugano, Switzerland
King Abdullah University of Science and Technology
Thuwal, Saudi Arabia

A BSTRACT
One of the bottlenecks on the way towards recursively self-improving systems
is the challenge of interestingness: the ability to prospectively identify which
tasks or data hold the potential for future progress. We formalize interestingness as an inductive heuristic for future compression progress and investigate its
predictability using tools from Kolmogorov Complexity and Algorithmic Statistics. By analyzing complexity-runtime profiles under Length, Algorithmic, and
Speed priors, we demonstrate that the inductive property of interestingness—the
capacity for past progress to signal future discovery—is theoretically viable and
empirically supported. We prove that expected future progress depends exponentially on the recency of the last observed breakthrough. Furthermore, we show
that the Algorithmic Prior is significantly more optimistic than the Length Prior,
yielding a quadratic increase in expected discovery for the same observed profile. These findings are experimentally confirmed across three diverse universal
computational paradigms.

1

I NTRODUCTION

A common notion of how a general recursively
self-improving open-ended intelligence might
be achieved is, in very simple terms, as a cycle
between two alternating phases (see Figure 1):
In the learning phase, a system uses a learning
algorithm—e.g., gradient descent or Reinforcement Learning (RL) techniques—to extract patterns and regularities in the available data, or
to gain the skills necessary to solve available
problems and tasks. In the generation phase,
the insights from the learning phase are used
to produce novel artifacts (synthetic data, new
tasks, hitherto unsolved problems). From these,
the system can then again learn new capabilities, ideally leading to never-ending progress.
To achieve true open-endedness, this cycle must
be fully autonomous. It cannot rely on humanin-the-loop filtering, hand-crafted curricula, or
synthetic data created by researchers.

Learn
using a
Learning Algorithm
(e.g., SGD, RL)
Training Data
Tasks, Problems,
Experiences

Cognitive System
Model, Agent

Generate
using an
Interestingness
Criterion

Figure 1: Minimalist depiction of a self-sustaining
learning cycle. The Learning phase derives new
skills or patterns from data, while the Generation
phase creates novel artifacts. To sustain true openendedness, the generation process must be guided
by a criterion that distinguishes learnable structure
from noise or already-acquired knowledge.

One example of such a system would be a
Large Language Model (LLM) that is iteratively trained on self-generated data, see, for
example Wang et al. (2023); Zelikman et al. (2024). It is well known that a naive realization of
such a setup leads to model collapse (Shumailov et al., 2024; Dohmatob et al., 2024). However,
there exist efforts to modify the generation process, or filter the generated data in such a way that
1

## Page 2

continued learning is possible (Lin et al., 2024; Herrmann et al., 2025b;a). Another example would
be an RL agent that pursues its own goals in an environment. The goals are chosen according to
some intrinsic motivation criterion (Schmidhuber, 1991c; Pathak et al., 2017; Colas et al., 2022).
With the success of large-scale models trained with gradient descent and RL techniques, it can be
argued that we have a good handle on the learning phase. Developing a generation phase that leads
to continued progress, on the other hand, remains an open problem. In the framing of Hughes et al.
(2024), how can we generate artifacts that are both novel and learnable? What criterion allows us to
select the samples, problems, tasks from which the system can learn something meaningful? How
can we distinguish between what is unlearnable, already learned, and so-far unknown but learnable?
How can we tell if such an artifact is interesting?
In this paper, we argue that interestingness is a prospective inductive heuristic for future compression progress. Previous measures of interestingness often provide a post-hoc account of what was
learned, while a self-improving system requires a way to predict what will be learned before committing significant computational resources. Our contributions are as follows:
• We formalize the Inductive Property of Interestingness using Complexity and Runtime profiles, showing that future compression breakthroughs can be statistically predicted from the
trajectory of past progress.
• We prove that the primary predictor of future progress is stagnation length: the probability
of a new compression ”drop” vanishes exponentially as the gap since the last progress
increases.
• We analyze how different priors over computable objects—Length, Algorithmic, and
Speed—govern this predictability. We demonstrate that the Algorithmic Prior is significantly more “optimistic” than the Length Prior, yielding a quadratic increase in expected
future progress for the same observed profile.
• We provide empirical validation across three computationally universal paradigms (2-Tag
systems, Rule 110 cellular automata, and Brainfuck), confirming that these theoretical
trends hold in physically realizable regimes.
We begin by discussing existing Interestingness measures, and arguing for the importance of
prospective criteria.

2

P ROPOSED C RITERIA OF I NTERESTINGNESS

In the following, we refer to the artifacts a cognitive system (the subject) learns from as objects.
This highlights the fact that interestingness is not necessarily an intrinsic property of an object in
isolation, but rather a relational property between the object’s structure and the subject’s current
internal state.
Count-based, Space Coverage, and Maximum Entropy An object can be deemed interesting if
it is uncommon—that is, if it has been encountered fewer times than other objects (Sutton, 1990;
Bellemare et al., 2016; Tang et al., 2017). In high-dimensional spaces, this requires a density model
to quantify novelty via smoothing. If an agent seeks to maximize the entropy of its state-visitation
distribution, it will, in the limit, converge towards a policy that encounters all reachable objects with
equal probability (Hazan et al., 2019; Mutti, 2023). In certain restricted settings, this is a reasonable
measure: if it is possible for the cognitive system to encounter all reachable objects multiple times,
uncommon objects yield the highest surprise in the Shannon sense. However, this does not naturally
lead to open-ended learning; the system eventually converges towards a uniform occupancy and
learning stagnates. Furthermore, if there are more possible objects than can ever be encountered, this
measure of interestingness completely depends on the chosen form of coarse-graining or smoothing.
In other words, it depends on a specific model.
Prediction Error, Adversarial Criterion This notion moves beyond mere counting by introducing a predictive model. Here, interestingness is the inverse of the probability assigned by the
model (the “adversarial” criterion). An object that is poorly predicted could be considered interesting (Schmidhuber, 1990; 1991a; Pathak et al., 2017). However, this fails to distinguish between
2

## Page 3

epistemic uncertainty (reducible through learning) and aleatoric uncertainty (irreducible randomness). This is the “Noisy TV” problem (Schmidhuber, 2010): a subject using pure prediction error
as a reward will get stuck observing a source of pure noise (like a static TV) because it is always
unpredictable, yet provides zero learnable structure.
Common approaches to tackle this problem share the insight that an object loses its interestingness
once nothing new can be learned about it.
Information Gain, Bayesian Surprise If our model is set up in a probabilistic way, for example
as a belief distribution over a set of hypotheses, then we can measure the information gain an object yields. Concretely, this is quantified as the Kullback-Leibler divergence between the posterior
distribution, given the object, and the prior distribution. In broader terms, an object is interesting to
the extent it leads to new insights and changes the model’s “world view” (Storck et al., 1995; Itti
& Baldi, 2005). Once nothing new can be learned from an object, the information gain subsides.
Information gain can be measured not just over a set of fixed concrete hypotheses, but also over
latent variables (Schmidhuber, 2003; Tishby & Zaslavsky, 2015; Sekar et al., 2020; Herrmann et al.,
2025b) or the predictions of existing data (Herrmann et al., 2025a).
Learning Progress, Competence Progress Closely related to information gain is the notion of
learning progress (Schmidhuber, 1991b; Oudeyer et al., 2007; Stout & Barto, 2010). Instead of
framing insight in terms of probabilistic inference and differences between posterior and prior, we
can ask: Does the object lead to progress on some pre-defined objective function? An object is then
interesting to the extent it improves the model’s performance. Whether this is a reasonable measure
of interestingness depends, of course, on the specific choice of objective function. Certainly not
all tasks or objective functions are rich enough to allow open-ended learning. However, for many
models—especially the ones we might want to use in the setups we mentioned, such as LLMs or
world models (Schmidhuber, 2015; Ha & Schmidhuber, 2018; Bruce et al., 2024)—there is one
dominant objective function: the negative log-likelihood (NLL). It can be argued that the success
of the NLL as a training objective for models is due to the strong connection between learning and
compression (Hutter, 2005; Delétang et al., 2023).
Compression Progress This leads us to the concept of interestingness as compression
progress (Schmidhuber, 2009; 2006). An object might be deemed interesting if it allows the model
to better losslessly compress all available data. For a full compression of the data, we must account
for the size of the model itself: what we measure is the number of bits required to describe the model
in addition to the bits required to encode the data given the model. This two-part encoding of objects is the core idea behind the Minimum Description Length (MDL) principle (Wallace & Boulton,
1968; Rissanen, 1978). The compression progress associated with an object is thus the reduction of
the total encoding size—the sum of the model complexity and the data residual—once the model
has incorporated the object. A rich description of compute-bounded and observer-dependent MDL
models has recently been presented by Finzi et al. (2026).
There are also alternative views of Interestingness, which do not require a strict definition or quantification, but may yet contribute to open-ended and self-improving systems.
Open-endedness emerges from social multi-agent interactions Here, Interestingness is not
treated as an intrinsic property of objects, or a relational property between a subject and an object,
but an emergent phenomenon of social interaction. Such settings span from competitive two-player
games (Schmidhuber, 1997; 1999) to complex multi-agent ecosystems involving theory-of-mind and
embedded agency (Meulemans et al., 2025). There, learning potential is often quantified through
disagreement: if a population of models exhibits high variance in their predictions of an object,
that object is deemed to contain unresolved, learnable structure (Pathak et al., 2019; Shyam et al.,
2019; Sekar et al., 2020; Sancaktar et al., 2022). Similarly, the notion of impressiveness (Lehman
& Stanley, 2012) suggests that an artifact is interesting if it serves as a “proof of work”—a hardto-reach state that signals computational effort to other agents. While we recognize the power of
these social dynamics, we argue they do not bypass the fundamental problem of interestingness,
they merely decentralize it. Whether an agent is filtering synthetic data or evaluating a peer’s “impressive” achievement, it is still performing a prospective assessment of future progress. Even a
co-evolutionary ecosystem (Pugh et al., 2016; Brant & Stanley, 2017) can be viewed as a single
3

## Page 4

macro-agent in a self-generating loop. Therefore, we believe that the inductive properties of learnability we analyze in the following sections remain relevant to these social systems.
We can predict human-distilled Interestingness via LLMs Another compelling alternative to
explicit algorithmic measures is the use of LLMs as a “Model of Interestingness”. The OMNI
framework (Zhang et al., 2023; Faldor et al., 2024) argues that because LLMs are trained on large
amounts of human-generated data, they have already internalized nuanced human notions of what
is worthwhile and novel. This has been shown to work in practice. But how far do we expect this
approach to generalize? OMNI fundamentally emulates human capacity for nuanced judgment; it
effectively asks: “What would a human want to learn next?” But what yields learning progress
for a human is not necessarily identical to what yields progress for an artificial subject. Humans
and our current AI systems possess vastly different learning architectures and existing knowledge
bases. Perhaps we will eventually converge to a shared conception of interestingness among general
intelligences—whether artificial or human. But if the goal is to reach general intelligence through
an open-ended process, we cannot assume that the current state of LLMs is already sufficiently
close to possess such a universal notion of interestingness. Furthermore, LLMs currently have no
privileged insight into their own internal compression frontiers—they can assess data solely based on
an external heuristic rather than an introspective assessment of their own potential for insight. True
autonomous open-endedness likely requires the ability to identify potential progress in domains that
human intuition has not yet charted. There it is not clear, to what extent an LLM can distinguish
potentially promising avenues from dead ends.
2.1

I NTERESTINGNESS AS E XPECTED C OMPRESSION P ROGRESS

Some criteria discussed above—namely, information gain, learning progress, and compression
progress—are closely related in this context: they all measure shifts in the subject’s uncertainty or
description length. Information gain provides a probabilistic view of these shifts, learning progress
provides an optimization-based view, and compression progress provides an algorithmic view. They
provide an introspective account, subjective to the system, of how much insight has been gained.
There is significant overlap, but no notion completely subsumes any other: Not all information gain
is necessarily compression progress, and information gain (as opposed to compression progress)
does not usually take the description length of the model itself into account. Learning progress can
be defined for various loss functions—not just NLL—and also ignores model size. For the theoretical analysis in this work, we choose compression progress, since it allows us to use the tools of
Algorithmic Information Theory (AIT). Despite their subtle differences, we expect that our results
for compression progress largely transfer to other notions of interestingness.
An important drawback of all these criteria is that they assume that the computational effort has
already been spent. In an open-ended setting, this assumption is untenable: the generation phase
must decide where to spend effort before the outcome is known. This means a useful interestingness
criterion must be prospective. It is not enough to know how much has been learned; we need to know
how much we can still learn. The criteria above are largely post-hoc: they quantify the progress
made after the computational effort of training has been expended. This makes them insufficient
for the “generation phase,” where the system must select promising objects from a vast space of
possibilities before committing significant resources to them.
In everyday speech, we often call a thing interesting because we have a feeling that it holds further
secrets, because we think that there is more to learn about it. This is the sense of “interesting”
we advocate for: a prospective heuristic that predicts future compression progress, based on past
experience. This leads to a fundamental question: to what extent and under which conditions is
such a prediction even possible? The following sections provide a formal treatment of this inquiry,
investigating the algorithmic conditions under which future progress can be rigorously predicted.
2.2

C AN W E L EARN H OW TO P REDICT C OMPRESSIBILITY ?

Before moving to the formal investigation, we consider whether the prediction of compressibility
can be treated as just another learning problem. As described, information gain, learning progress,
and compression progress measures require running the inference or learning algorithm to evaluate
an object. This makes them not directly usable in an open-ended setting: it is not possible to simply
4

## Page 5

“train on everything” to see what works. Doing so is not only computationally prohibitive but
also risks model collapse, as mentioned before. Instead, we want to predict these measures before
investing the effort to learn from them. The natural approach when trying to predict “post-hoc”
data is learning how to predict it. This is indeed what happens when compression progress is used
as an intrinsic reward for an RL agent, such as in a Controller-Model setup (Schmidhuber, 2015;
Kompella et al., 2017). Optimal Bayesian exploration in dynamic environments Sun et al. (2011)
formalizes the expected information gain as a “curiosity” Q-value. However, the cost of computing
an optimal policy is exponential in the number of look-ahead steps, making it infeasible in many
realistic settings—again, requiring a learnable approximation.
Meta-cognitive properties like interestingness and curiosity values can be difficult to learn for several
reasons: Non-stationarity—Interestingness is a moving target. As the subject learns, an object that
was once insightful becomes boring, requiring the meta-model to constantly adapt to the subject’s
changing state. Data Sparsity and Cost—Ground-truth labels for progress are expensive to obtain,
as they might require executing a full training phase just to evaluate a single data point or task.
Credit Assignment—In the many batches of data required for training, it is profoundly difficult to
identify which specific samples contributed to the reduction in loss. This credit assignment problem
makes it hard for a predictor to associate specific object features with the resulting learning progress.
Still, is it possible to predict compressibility? Essentially, we are asking about the inductive property of interestingness: can we infer how much there is yet to learn, and how easily accessible
that learnable content is, based on the trajectory of how much we have already learned? Despite
these challenges, the algorithmic structure of the data provides a stable ground—hence our turn to
Algorithmic Information Theory.

3

RUNTIME AND C OMPLEXITY P ROFILES

To analyze interestingness and its inductivity with sufficient generality, we move to an abstract
setting using the tools of Algorithmic Information Theory. This section introduces the necessary
concepts and results, more details can be found in Li & Vitányi (1990) and Vereshchagin & Shen
(2016). We consider all data and artifacts as binary strings x ∈ {0, 1}∗ . Let K(x) denote the standard prefix-free Kolmogorov complexity of x: the length of the shortest program p on a universal
prefix Turing machine that halts and outputs x. We are not merely interested in the absolute compression limit K(x), but in the compression progress made as a function of computational effort.
Let K r (x) be the time-bounded Kolmogorov complexity: the length of the shortest program that
computes x within r steps. This bounded complexity allows us to formalize learning as a trajectory
of algorithmic discovery, where increasing computational resources uncover progressively shorter
descriptions of the data.
Our system has a history of experiences, already partially compressed into some form B. This
representation B is the current state of our model. Now the systems observes a new object o. A
new object is introduced by concatenating it with B. By this concatenation, we are asking “is o
interesting in the current context?”, instead of “is o interesting, in and of itself?”. This is exactly the
relational property between model and object we discussed at beginning of Section 2.
Now three qualitatively different things can happen. First, o could be algorithmically random relative to B—it carries no learnable regularities, and the compression of Bo behaves as if B alone
were being further compressed, with o contributing only irreducible noise. Second, o could be itself
compressible—it contains internal regularities that a short program can exploit, yielding immediate
but local compression progress. Third, and most interestingly, o and B could be relationally compressible: o contains structure that unlocks new descriptions of B itself, or vice versa—B provides
context that makes o dramatically shorter to describe. This third case is precisely what we mean by
o being interesting in context. It could of course also be some mixture of these three cases. The
point is, the interestingness of object o, in this framing, is measured by the expected compression
progress of Bo. For our theoretical analysis, we simply define x := Bo. Since we want a prospective
measure—one that from past compression predicts future compressibility—we study not only the
final compression K(Bo), but the whole trajectory r 7→ K r (Bo): how description length decreases
as more computational effort is allowed. A drop in this profile at runtime r represents a compression
breakthrough achievable with effort r. Interestingness is then the question of whether this profile,
observed up to a current runtime budget R, will continue to drop for larger r > R.
5

## Page 6

Complexity vs. Runtime Profiles To study this discovery process, we use the complexity vs.
runtime profile (Vereshchagin & Shen, 2016; Bauwens, 2010; Antunes et al., 2017):
Dx := {(r, c) | K r (x) ≤ c}.
The boundary of this profile, min{c | (r, c) ∈ Dx } = K r (x), tracks the shortest description of x
available given a runtime budget r. An object is logically deep (Bennett, 1988) if this boundary continues to drop significantly even for very large r. Let nx denote the length of string x, and kx denote
the complexity K(x). The fastest way to compute x is the trivial program “return x”, which has
length nx plus a negligible constant. Since kx is the complexity of the shortest program computing
x, kx is the complexity value that the boundary of Dx will eventually reach, given sufficient runtime
(see Figure 2, top). Our central question is about the inductive properties of the profile: Does the
shape of Dx for r ≤ R for some runtime cutoff R allow us to predict the existence of further “drops”
in complexity for r > R?
Log-Size vs. Complexity Profile and Sophistication
To leverage results from algorithmic statistics, we also
make use of a related profile: the log-size vs. complexity
profile Px :
Px := {(i, j) | ∃A s.t. x ∈ A, K(A) ≤ i, log #A ≤ j},

Complexity

Dx

nx

kx

where each A ⊆ {0, 1}∗ is a finite set of binary strings.
The boundary of Px represents, for a given set complexity, the log-size of the smallest set containing x. From
any set containing x, it is possible to construct a two-part
BB (m x )
Runtime
description of x, consisting of the set itself (the model)
and an identifier of x within the set (the data-to-model
code, also called residual). One simple set containing x (i , j ) ↦ BB (i ), j − BB (i )
(i , j ) ↦ (BB (i ), i + j )
(
)
is always the set consisting of all strings with length nx .
The smallest set is the singleton set containing only x
Log-Size
itself, which means it has complexity kx . The boundary
of the Px profile always has a negative slope of at most
nx
Px
−1, reflecting the trivial exchange between halving the
set size at the cost of adding one bit to the description
length of the set. A “drop” in Px occurs when the boundary falls below the line of slope −1. Such drops indicate
that the corresponding model contains additional structural information about the string, beyond the random k − m
x
x
information of the index. The point where the boundary
last meets the −1 slope line before following it indefinitely defines the sophistication of x, representing the
mx
kx
Complexity
complexity of all the structural, non-random information contained in x (Koppel, 1987; Antunes & Fortnow,
2009). We refer to the complexity value of this point as Figure 2: Profiles and their relationship. (Top) The complexity vs. runmx (see Figure 2, bottom).
time profile Dx of a string x, starting
The Px ↔ Dx Correspondence The relationship be- with minimum complexity nx for fast
tween complexity vs. runtime and log-size vs. com- programs and dropping to kx with sufplexity profiles is bridged by the Busy Beaver function ficient runtime. The fastest runtime of
BB(k)—the maximum number of steps a halting k-bit a program with length kx that computes
program can run. BB is uncomputable and extremely x is BB(mx ), where BB is the busyfast-growing. But it yields a universal time-scale that ab- beaver function. (Bottom) The log-size
stracts away machine dependence. With this re-scaling, vs. complexity profile Px of the same
Px and Dx are approximately affine transforms of each string. Both profiles are—up to logarithmic precision—affine transforms of each
other. The transform
other, when BB is used to convert com(i, j) 7→ (BB(i), i + j)
(1) plexity values into runtimes.
−1

−1

converts a log-size vs. complexity profile Px into a complexity vs. runtime profile Dx , within
logarithmic precision O(log |x|) (see Vereshchagin & Shen (2016), Theorems 4 and 6). The inverse
6

## Page 7

transform, from Dx to Px , is of course possible as well. This correspondence is profound: it implies
that every drop in Px (a new non-trivial model with a higher complexity) corresponds to a drop in
Dx (a progress in compression when the maximum runtime is increased). Figure 2 illustrates the
connection between the two profiles.
3.1

H OW P ROFILES R ELATE TO C URRENT M ACHINE L EARNING

Both types of profiles, Dx and Px , can be used to analyze important machine learning methods.
The boundaries of the profiles correspond to optimal limits, which most real-world setups will not
necessarily find. Still, we believe it is reasonable to assume that a well-calibrated system will stay
close to the theoretical boundary, allowing the transfer of our theoretical analysis to machine learning
practice.
Neural Networks & Gradient Descent Assume we train a neural network with Stochastic Gradient Descent (SGD) on some data x using an NLL objective. We can plot the trajectory of training in
the (i, j) space of the Px profile, with the complexity of the weights on the x-axis and the log-size
of the set of inputs assigned non-negligible probability on the y-axis. At random initialization, the
network computes a near-uniform function over inputs—high log-set-size. The weights have initially very low complexity: All that is needed in order to describe the weights is the random seed
and the random number generator. The functional complexity of this map is also low, since it can
be described simply as “approximately uniform.” As SGD proceeds, the function becomes more
specific: log-set-size decreases as the model assigns higher probability to training data, and model
complexity increases as the learned map encodes more structure, and the weights become more refined. If the network merely memorizes the data, this progression follows the trivial slope of −1:
each additional bit of weight complexity eliminates roughly half the plausible candidates, with no
net compression gain. A genuine structural discovery—for example the network finding a regularity
that explains many examples at once—corresponds to a drop below this slope: description length
falls faster than one bit per bit of added complexity. This is exactly a drop in the Px profile, and in
MDL terms, it is the moment the two-part code (weight complexity + NLL) decreases. In practice,
SGD instantiates a single trajectory through this space, not necessarily the optimal boundary of Px ,
but the qualitative structure—periods of slope-−1 memorization punctuated by drops corresponding
to genuine discoveries—should be preserved.
The same story can be told in the Dx framing, where the connection to effort is more direct. Here the
y-axis is total description length—weight complexity plus NLL—and the x-axis is runtime, meaning
the number of gradient steps taken. Each drop in this profile represents a point where additional
compute yielded a genuine compression gain rather than mere redistribution of bits between model
and identifier.
Chain-of-Thought and Recurrent Reasoning Chain-of-Thought (CoT) reasoning maps naturally onto the Dx profile. Each reasoning step extends the computation used to produce the final
answer; thus, reasoning steps are counted on the x-axis. The y-axis represents the description length
of the answer given the reasoning trace so far: how many bits are needed to specify the correct answer once the trace is fixed. The model complexity does not change during CoT reasoning; it simply
provides a constant offset. A drop in this profile occurs where longer, more deliberate, more effortful
reasoning leads to higher likelihood of the target. The same framing applies to depth-wise recurrent
architectures, where each recurrence step plays the role of a reasoning token: runtime depth is the
x-axis, and a drop corresponds to a recurrence step that increases the likelihood of the correct output.
Model Scaling Model size offers a third axis along which effort can be scaled. When models of
increasing parameter count are each trained for a fixed number of SGD steps, they trace a trajectory
in the Px profile: parameter count—after sufficient training—is a proxy for the complexity of the
model (x-axis), and the NLL on training data is the log-size of the set of plausible inputs (y-axis). A
drop in this profile occurs when a larger model finds a description of the data that is shorter than the
−1-slope extrapolation from smaller models—that is, when increased capacity enables a genuine
structural discovery rather than merely additional memorization.
Alternatively, the amount of training compute provides a more direct correspondence to the Dx
profile: Training FLOPs are counted on the x-axis and total description length—weight complexity
7

## Page 8

plus NLL—on the y-axis. Here, a drop occurs when additional compute yields genuine compression
of the full system, not merely redistribution between model size and loss. This total description
length can be approximated empirically by the area under the training loss curve, via prequential
coding (Blier & Ollivier, 2018): encoding each training example sequentially given the model at
that step accumulates the per-step description lengths, approximating the MDL two-part cost.
3.2

C OUNTING S TRINGS WITH S PECIFIC P ROFILES

Results from Algorithmic Statistics quantify how many strings exist that follow a specific profile
shape. Let P be a valid log-size vs. complexity profile: an upward-closed set of integer pairs
whose boundary has a slope of at most −1, or formally, for which (a, b + c) ∈ P =⇒ (a +
b, c) ∈ P ∀a, b, c. For P , we define three characteristic values: The log-size value of the leftmost
boundary point nP := min{r | (0, r) ∈ P }, the complexity value of the rightmost boundary point
kP := min{r | (r, 0) ∈ P }, and the complexity value of the point where the boundary meets the
diagonal line leading to (kP , 0), namely mP := min{(r, kP − r) ∈ P }. These values correspond to
the length nx , complexity kx , and sophistication mx of a string x that has a profile Px of shape P .
Vereshchagin & Shen (2016) (Theorem 19) lower bound the number of strings that have a profile
close to P :
#{x | Px ≈ P } ≥ 2kP −mP +O(1) ,
(2)
where the closeness is of order O(C(P ) + log nP ). Theorem 20 of the same work proves the
maximum number of strings following a profile close to P : There are at most
#{x | Px ≈ P } ≤ 2kP −mP (ϵ)+2ϵ+O(log np )

(3)

strings that are ϵ close to profile P . The value of mp (ϵ) is similar to mp .
The first important observation is that for any given valid profile P , there exist strings which have
a profile close to it. The term kP − mP represents the “random” part of a string following profile
shape P —the bits that cannot be further compressed into a structural model. Crucially, the number of strings with a given profile is dominated by this residual randomness. This suggests that
while structure is rare, strings sharing same structural profile are plentiful, differing only in their
structureless noise. The value nP , i.e. the log-length associated with profile P , contributes only
logarithmically, compared to kP and mP , to the upper bound of the number of strings. The exact
shape of the profile—beyond the values nP , kP and mP —only plays a role via its complexity C(P )
in the closeness to the lower bound of strings.

4

Q UANTIFYING THE I NDUCTIVITY OF I NTERESTINGNESS

We have defined interestingness as the expected future compression progress when more effort is
expended, and are interested in its inductive properties—namely to what extent past progress implies future progress. The concepts introduced in the last section give us a way to quantify exactly
this. The proofs here are for log-size vs. complexity profiles, but the P ↔ D correspondence
(Equation 1) allows straightforward conversion of all results to complexity vs. runtime settings.
We formalize the inductivity of interestingness as follows: If we observe a partial profile P̂ up to
(but not including) a complexity cutoff t, what can we infer about its continuation? Given the P̂ , how
likely is it that a string x with this partial profile is further compressible? How much compression
progress can we expect? When will the next compression progress (i.e., drop in the profile) happen?
What is the expected complexity at the last drop (mx ) and the expected singleton complexity (kx )?
To formulate these expectations, we must assume a prior probability distribution over all possible
strings that we might encounter. This prior represents the “world” our learning system inhabits.
Since there are infinitely many such computable strings, it is not possible to assign a uniform nonzero probability to all of them. Instead we investigate three very general priors over strings: the
Length Prior, the Algorithmic Prior and the Speed Prior. As we will see, the inductivity properties
of interestingness depend on the choice of prior.
Analogously to the values nP , kP , and mP for a full profile P , we define the values n̂, k̂, and m̂
for the partial profile P̂ . That means n̂ is the minimal log size at minimal complexity, and the last
8

## Page 9

Log-Size

n̂

observed:

expected:

P̂

Px

k̂ − m̂

stagnation
length

m̂

t

k̂

mx

expected
compression
progress

kx

Complexity

Figure 3: The partial profile P̂ is defined up to observation cutoff t. It has the characteristic values
n̂, k̂, and m̂. For a string x with the initial partial profile P̂ , the expected continuation Px has its last
drop at complexity mx , and a singleton complexity of kx . Theory and experiments show that the
stagnation length t − m̂ determines the expected compression progress k̂ − kx .
observed drop lands at the point (m̂, k̂ − m̂). By saying that we observe, or condition on, a partial
profile P̂ , we mean that the full profile Px of a string x, sampled from a prior distribution, coincides
precisely with P̂ , up to complexity t. This means nx = n̂. If there is no further drop at or after t,
this also means that mx < t, mx = m̂, and kx = k̂. If there is a further drop, then mx ≥ t > m̂ and
kx < k̂. Figure 3 illustrates this setup. As it turns out, the property which—at least for Length and
Algorithmic Priors—overwhelmingly predicts the probability of a future drop (i.e., p(mx ≥ t)) and
of future compression progress (i.e., k̂ − kx ) is t − m̂: the gap between the last observed complexity
drop and the observation cutoff. The larger this stagnation length, the less likely further compression
progress becomes1 .
The bounds from Equations 2 and 3 tell us how many strings exist for a given profile shape. Given a
priori probabilities of strings, this allows the calculation of expectations, which we will now do for
the three mentioned prior distribution.
4.1

L ENGTH P RIOR

The simplest prior considers only string length, effectively asking for the probability that a monkey
randomly typing bits generates x. To ensure this is a valid semi-measure, we use a prefix-free
encoding (e.g., duplicating bits and ending with 01). With that, the length prior is defined as
L(x) := 2−(2|x|+2) .

(4)

Proposition 4.1. Let P̂ be an observed partial profile up to (but not including) complexity t, with the
last observed drop at (m̂, k̂ − m̂). Assuming the object x producing P̂ is sampled from the Length
Prior L, the following properties hold:
(i) Given P̂ , the probability of a further drop in the profile Px at any complexity ≥ t is:
pL (mx ≥ t | P̂ ) = 2−(t−m̂)+O(log n̂) .

1
The relationship between Px and Dx profiles, stagnation length and expected continuation can be
explored in the interactive diagrams at https://inductive-interestingness-2026.github.io/future-compressionprogress/#theory

9

## Page 10

(ii) Given the existence of such a drop and assuming k̂ − t ≫ 0, the expected complexity of x
is:
Ex∼L [kx | P̂ , m ≥ t] ≈ k̂ − 2.
(iii) Without conditioning on a further drop, the expected further compression progress is:
k̂ − Ex∼L [kx | P̂ ] = 2−(t−m̂)+O(log n̂) .

The proof can be found in Appendix A.1. We can see that the stagnation length t − m̂ determines
both the likelihood of future compression and the magnitude of expected progress.
4.2

A LGORITHMIC P RIOR

We can explain the Algorithmic or Solomonoff prior (Solomonoff, 1964) in similar terms as the
length prior. But instead of the monkey typing the string directly, we now ask for the probability
of the monkey typing a program that, when run on a prefix Turing machine U , outputs x. The
Algorithmic prior is
X
M (x) :=
2−|p| .
(5)
p:U (p)=x

This prior prefers algorithmically simple strings (ones with a short description length) as opposed to
the Length Prior, which prefers short strings.
Proposition 4.2. Assuming the object x producing P̂ is sampled from the Algorithmic Prior M
rather than the Length Prior, the following properties hold:
(i) The probability of a further drop at or after complexity t is:
1
pM (mx ≥ t | P̂ ) =
,
2−m̂+O(log n̂)
1 + 2−t+O(log n̂) +2−k̂+O(log n̂)
which, for k̂ − t ≫ 0, simplifies to:
pM (mx ≥ t | P̂ ) ≈ 2−(t−m̂)+O(log n̂) .
(ii) Given the existence of such a drop, the expected complexity of x is:
Ex∼M [kx | P̂ , m ≥ t] ≈

k̂ + t
.
2

(iii) Without conditioning on the existence of a further drop, the expected further compression
progress is:
k̂ − Ex∼M [kx | P̂ ] ≈ 2−(t−m̂)+O(log n̂) .
For the proof, please see Appendix A.2. For the Algorithmic Prior, further compressibility is equally
determined exponentially by t − m̂. However, we can show that the Algorithmic Prior yields higher
expected compression than the Length Prior.
Proposition 4.3. Assuming k̂ − t ≫ 0 and t − m̂ ≫ log n̂, the Algorithmic Prior M yields significantly higher expectations for future insight than the Length Prior L. Specifically, the following
ratios hold:
(i) The ratio between the further drop probabilities is approximately linear in the remaining
complexity gap k̂ − t:
pM (mx ≥ t | P̂ )
≈ k̂ − t − 1.
pL (mx ≥ t | P̂ )

10

## Page 11

(ii) The ratio between the expected further compression progress is approximately quadratic in
the remaining complexity gap:
k̂ − Ex∼M [kx | P̂ ]
k̂ − Ex∼L [kx | P̂ ]

≈



1
k̂ − t − 1 k̂ − t .
4

The proof can be found in Appendix A.3. These ratios demonstrate that the inductive property of
interestingness—the capacity for past compression progress to signal future discovery—is significantly more robust under the assumption of the Algorithmic Prior.
While our primary analysis considers the indefinite future, we show in Appendix A.1.5 and A.2.5
that the probability of discovery is heavily concentrated near the current observation threshold t. For
any finite computational window, the likelihood of a “breakthrough” vanishes exponentially as the
gap since the last progress increases, providing a justification for prioritizing tasks with the most
recent “aha!” moments.
4.3

S PEED P RIOR

The algorithmic prior M is uncomputable, and it is impossible to obtain exact samples from it. This
stems from the fact that the programs generated by a random source may never halt—a property that
is generally undecidable. The Speed Prior S(x) (Schmidhuber, 2002) addresses this by penalizing
both program length and runtime. Intuitively, for the Speed Prior, the monkey has to first spell out
the maximum runtime in a prefix-free format, and then the program computing x. If the program
has not halted before the specified runtime, the output is set to the empty string. We write p →i x
iff it takes 2i−|p| steps for program p to compute output x. The speed prior is defined as
S(x) :=

∞ X
X

2−(i+|p|) .

(6)

i=1 p→i x

It is closely related to Levin Complexity Kt(x) = min{|p| + log time(p) : U (p) = x} (Levin,
1984).
Proposition 4.4. Assuming the object producing P̂ is sampled from the Speed Prior S, the following
properties hold:
(i) The probability of a further drop at or after complexity t is:
pS (mx ≥ t | P̂ ) ≈ 0.

(ii) Given the existence of such a drop, the expected final complexity is:
Ex∼S [kx | P̂ , m ≥ t] ≈

k̂ + t − 1
.
2

(iii) Without conditioning on the existence of a further drop, the expected further compression
progress is:
k̂ − Ex∼S [kx | P̂ ] ≈ 0.

The proof can be found in Appendix A.4. The Speed Prior is the most “conservative”. Because it
penalizes runtime, it assumes that if a faster way to compress the string existed, it would have been
found already. This prior essentially treats the current frontier of compression as the final one. It
should be mentioned that this, at least to a certain extent, is an artifact of the extreme runtimes of the
BB function. In practice, more realistic runtimes lead to a milder decrease of expected compression
progress.
11

## Page 12

[m] m

2.0

t m

1.5
1.0
0.5
0.0
0

2

4

6

8

t m

Expected Compression Progress

Length
Algorithmic
Speed

2.5

10 12 14

Length
before t + 1
Algorithmic
before t + 1
Speed
before t + 1

4
3
2
1
0
0

2

4

6

8

t m

10 12 14

Figure 4: The expected difference between the complexity of the last drop m and the last observed
drop m̂ (left), and the expected future compression progress (right). Both are plotted as a function
of the stagnation length t − m̂, for the Length, Algorithmic, and Speed Prior. The right plot also
shows the expected progress immediately after the observation cutoff t. As we can see, this is where
the majority of the expected progress should happen.

4.4

D ISCUSSION : T HE I NDUCTIVE P ROPERTY OF I NTERESTINGNESS

With Equation 1, it is possible to transform the above results from Px profiles to complexity vs.
runtime profiles Dx , since the strings—and hence also the number of strings—with a certain P profile shape are the same the ones with the corresponding D-profile shape. Thus, we see that under
standard priors, the “Inductive Property of Interestingness” holds a specific form: past compression
progress can be an indicator of future progress, but only if that progress is recent relative to the
computational effort expended. As shown in Figure 4, if the stagnation length t − m̂ is small,
there is an expectation for future drops, at least for the Length and Algorithmic Prior. This may
justify investing resources into objects that have recently yielded insight. Conversely, after a long
stagnation, the probability of a future “aha!” moment vanishes exponentially. Note, however, that
this does not mean that it is impossible: as mentioned in Section 3.2, all valid profile shapes are
closely followed by some strings. They are just rare under the priors we investigated. But in general,
all else being equal, the most promising object for further engagement is the one which exhibited
the most recent progress. In our theoretical analysis, the size (as long as it is more than logarithmic
in nx ) and the number of observed drops play only negligible roles compared to the recency of the
last drop. This stands in contrast to empirical methods which often take the magnitude of the most
recent progress as primary indicator (Baranes & Oudeyer, 2013; Kanitscheider et al., 2021; Gaven
et al., 2025).
A caveat of the Px ↔ Dx correspondence is its use of the Busy Beaver function. Because BB grows
faster than any computable function, the runtimes discussed here are for the most part physically
unrealizable. However, BB serves a vital theoretical role: it abstracts away machine dependence,
ensuring these results reflect the intrinsic algorithmic nature of the objects rather than the specifics of
a reference computer. This machine independence is important, since it is difficult to justify singling
out any particular computer as the “most basic” or “most universal” (Müller, 2010).
Another potential concern regarding our treatment of interestingness is the apparent disregard for
content. Perhaps a system should not predict future progress based solely on the shape of a complexity profile, but rather on the semantic nature of the object itself. From this perspective, an agent
can recognize a task as interesting because it identifies familiar motifs—physics-like patterns, linguistic structures, or causal hierarchies—which tend to yield to further analysis. We argue, however,
that accounting for the content is analogous to choosing what kind of prior to use. To an agent with
no domain knowledge, the curve is the only universal signal available. But as a system matures, it
develops meta models of compressibility—essentially domain-specific priors. These models allow
the agent to classify strings into different “structural families.” For instance, a string known to contain large amounts of random noise can prompt a prior algorithmically favoring objects that plateau
early, while a string representing a mathematical proof might elicit a prior that favors deep objects
12

## Page 13

and steady progress over many drops. Still, our analysis suggests that the complexity profile itself
serves as a content-agnostic summary of an object’s potential.
While the findings in this section are theoretical, they provide some conceptual grounding. They
suggest that “interestingness” can be a principled heuristic for navigating the space of computable
objects. To corroborate our findings, in the next section, we test the inductive property of interestingness experimentally in three different computationally universal paradigms.

5

E MPIRICAL R ESULTS

The theoretical results from the previous section hold only for the busy beaver regime, which involves runtimes that are not physically realizable. While they provide insight into the fundamental
algorithmic properties of objects and their effort-bounded compressibility, it is not immediately obvious how relevant these results are to real-world scenarios. To address this, we conduct empirical
experiments that mirror our theoretical results. We choose three fundamentally different, yet still
universal and practical, computational paradigms that represent a wide variety of possible universal
computers: 2-Tag systems, elementary cellular automata with Rule 110, and the Brainfuck (BF)
language.
In each of these systems, we run all programs up to a certain length with generous runtime limits.
This allows us to construct real-world runtime vs. complexity profiles for all objects (i.e., output
strings) that are computed by multiple programs with different runtimes. From these profiles, we
can compute the relationship between steps since the last observed progress and the empirically
achieved further compression progress (the equivalent to k̂ − kx ). We also compute the number
of steps between the last observed progress, and the last overall progress (the runtime equivalent
of mx − m̂). Using importance sampling, we re-weight objects based on their prior probabilities
and plot the curves in Figures 5, 6, and 7. These are the empirical equivalents of the theoretical
expectations shown in Figure 4.

3.0

Length
Algorithmic
Speed
Steps Since Last Progress

2.5
2.0
1.5
1.0
0.5
0.0
0

10
20
30
40
Steps Since Last Progress

Future Compression Progress

Final Progress Relative To Last

Recent compression progress implies further compression progress in the future, especially under
the assumption of the Algorithmic Prior. The most significant difference from the theoretical results is with respect to the Speed Prior: in the heavily constrained empirical setting, the logarithmic
bias against long runtimes is less pronounced. This is especially the case for Rule 110 cellular automata, for which—due to their construction—no programs with very short runtimes exist, because

50

Length
within 10 steps
Algorithmic
within 10 steps
Speed
within 10 steps

2.5
2.0
1.5
1.0
0.5
0.0
0

10
20
30
40
Steps Since Last Progress

50

Figure 5: 2-Tag Systems. The average step of the final compression progress (left), and the average remaining compression progress (right), relative to the most recent progress. Plotted as a
function of the steps since this most recent progress. As the number of these steps (the stagnation
length) increases, the average remaining compression progress vanishes. Curves shown for outputs
weighted with the Length, Algorithmic and Speed Prior. The right plot uses lighter shades to indicate near-term future progress occurring shortly after the observation cutoff. These results mirror
the theoretical findings from Section 4.
13

## Page 14

Length
Algorithmic
Speed
Steps Since Last Progress

800
600
400
200
0
0

Future Compression Progress

Final Progress Relative To Last

1000

15.0

Length
within 1000 steps
Algorithmic
within 1000 steps
Speed
within 1000 steps

12.5
10.0
7.5
5.0
2.5
0.0
0

500 1000 1500 2000 2500 3000
Steps Since Last Progress

500 1000 1500 2000 2500 3000
Steps Since Last Progress

100

Length
Algorithmic
Speed
Steps Since Last Progress

80
60
40
20
0
0

Future Compression Progress

Final Progress Relative To Last

Figure 6: Rule 110. Analogous to Figure 5. Due to there not being any programs with very short
runtimes, the difference between Algorithmic Prior and Speed Prior is less pronounced.

Length
within 100 steps
Algorithmic
within 100 steps
Speed
within 100 steps

6
5
4
3
2
1
0
0

200 400 600 800 1000
Steps Since Last Progress

200 400 600 800
Steps Since Last Progress

1000

Figure 7: BF. Analogous to Figures 5 and 6. In all three figures, results are plotted with the standard
error. It is noticeable only here.

programs typically require a “warm-up” period to generate complex glider interaction. The exact
experimental setups for the three systems are detailed below2 .
2-Tag (Figure 5) In this system, we run 2-Tag systems (Post, 1943) with the alphabet {a, b, c, H},
where H is the halting symbol. These kinds of systems have been shown to be Turing complete (Wang, 1963; Cocke & Minsky, 1964). We enumerate all possible production rules up to a
combined length of 13, with H appearing only at the end of a single rule. The starting word is
always ‘aaa’. This leads to approximately 120 million programs which we run for up to 100k steps.
If no output is produced within this limit, we consider the program non-halting.
Rule 110 (Figure 6) Rule 110 is a Turing-complete elementary cellular automaton (Wolfram,
1983; Cook et al., 2004). We use a state of size 512 with a cyclic boundary condition3 . The programs
are defined as the leftmost bits of the tape, up to the last value of 1. We enumerate all programs up
to length 25, resulting in approximately 34 million simulations. A program halts as soon as any
particular state appears for a second time (which means that there is a cycle). This state is then the
output of the program. If no state repeats within 100k steps, we consider the program non-halting.
2

Detailed interactive visualization of the results in this section can be found at https://inductiveinterestingness-2026.github.io/future-compression-progress/#experiments
3
We do this purely for practical reasons and are aware that this technically reduces the automaton to a finite
state machine.

14

## Page 15

BF (Figure 7) BF (Müller, 1993) is a highly compact Turing-complete programming language.
Since we are not providing any external inputs, we omit the read instruction ‘,’. We enumerate all
programs up to length 11 consisting of the remaining 7 instructions, leading to approximately 2.3
billion different programs, which we run for up to 100k steps.

6

C ONCLUSION & F UTURE W ORK

We have argued that Interestingness is a necessary algorithmic heuristic for autonomous open-ended
intelligence. By formalizing interestingness as a prospective assessment of future compression
progress, we have grounded the concept in the rigorous framework of Algorithmic Information Theory. Our analysis of priors over computable objects—Length, Algorithmic, and Speed—reveals that
the “inductive property of interestingness” is theoretically and empirically viable: past compression
progress can indeed signal the potential for future discovery. With increasing stagnation length (gap
since the last observed compression progress), the expected future compression progress diminishes
exponentially. The exact inductivity properties, however, depend on the choice of prior.
This reliance on specific priors, in particular, warrants further investigation. An inversion of our
inquiry could lead to further insights: if we take the existence of inductive interestingness—the
property that past compression progress reliably predicts future insight—as given, what must be
true about the underlying distribution of objects? This is a fundamental question for recursive selfimprovement: how must a “world” be structured to enable never-ending progress? Our previous
analysis of universal priors suggests a somewhat limited memory; the probability of future progress
is largely determined by the recency of the last drop. However, in structured domains, we intuitively
expect that the entire history of progress matters. We do not expect long, steady sequences of discovery to terminate abruptly. This property of sustained, multi-level learnability can be characterized as
scale-free (Barabási & Albert, 1999) emergence. In algorithmic terms, drops in the Px profile represent transitions between different levels of description or emergence (Bédard & Bergeron, 2022).
If an object exhibits scale-free emergence, its profile contains a steady continuation of such drops
across many orders of magnitude of complexity. Natural phenomena—such as biological systems,
or weather and climate—appear to possess this property: they provide an almost endless well of regularities where each discovery uncovers a new layer of puzzles. Also synthetic artifacts with similar
characteristics exist: for example, certain fractals like the Mandelbrot set, or cellular automata like
Conway’s Game of Life. For such objects, we would expect that a long history of past compression
progress is a more robust indicator of future learnability. While Jansma & Hoel (2025) have shown
that such objects exhibiting causal contributions which are spread out across many levels of coarsegraining can be engineered, it remains a challenge to formally define the conditions required for a
prior to prefer these scale-free structures.
Furthermore, we believe that to move beyond human-in-the-loop systems and towards truly selfimproving open-ended intelligence, introspective assessment of our models is necessary. Current
machine learning objectives focus almost exclusively on minimizing post-hoc loss. To achieve autonomy, we must develop introspective models capable of predicting their own learning progress.
This requires architectures that do not just compress data, but explicitly model their own “compression frontier”—identifying where an increase in computational effort is likely to yield the highest
gain. Our results suggest that one practical approach is to track how recently substantial progress
was made on the data or tasks under consideration. An autonomous agent must have the ability to decide whether an object is boring (meaning additional runtime will not yield further compression) or
interesting (meaning it holds the potential for a complexity drop given more reasoning tokens). Crucially, the exact nature of the computational effort in question requires a more rigorous taxonomy.
Whether defined by longer recurrence, increased thinking steps, additional gradient descent iterations, or expanded model capacity, the underlying algorithmic relationship between these diverse
resources remains a vital open question for future research. It remains to be seen to what extent
complexity and runtime profiles could allow us to view these types of computational effort under
the same lens, and taking recent progress in one domain also as an indicator for future potential in
another.
By shifting our focus from pure learning to the principled selection of what to learn, we can begin
to build systems that do not merely solve the tasks we give them, but autonomously seek to discover
the richness of the universe they inhabit.

15

## Page 16

R EFERENCES
Antunes, L. and Fortnow, L. Sophistication revisited. Theory of Computing Systems, 45:150–161,
2009.
Antunes, L., Bauwens, B., Souto, A., and Teixeira, A. Sophistication vs logical depth. Theory of
Computing Systems, 60(2):280–298, 2017.
Barabási, A.-L. and Albert, R. Emergence of scaling in random networks. science, 286(5439):
509–512, 1999.
Baranes, A. and Oudeyer, P.-Y. Active learning of inverse models with intrinsically motivated goal
exploration in robots. Robotics and Autonomous Systems, 61(1):49–73, 2013.
Bauwens, B. Computability in statistical hypotheses testing, and characterizations of independence
and directed influences in time series using Kolmogorov complexity. PhD thesis, Ghent University,
2010.
Bédard, C. A. and Bergeron, G. An algorithmic approach to emergence. Entropy, 24(7):985, 2022.
Bellemare, M., Srinivasan, S., Ostrovski, G., Schaul, T., Saxton, D., and Munos, R. Unifying countbased exploration and intrinsic motivation. Advances in neural information processing systems,
29, 2016.
Bennett, C. H. Logical depth and physical complexity. In The Universal Turing Machine: A Half
Century Survey, volume 1, pp. 227–258. Oxford University Press, Oxford and Kammerer & Unverzagt, Hamburg, 1988.
Blier, L. and Ollivier, Y. The description length of deep learning models. Advances in Neural
Information Processing Systems, 31, 2018.
Brant, J. C. and Stanley, K. O. Minimal criterion coevolution: a new approach to open-ended search.
In Proceedings of the Genetic and Evolutionary Computation Conference, pp. 67–74, 2017.
Bruce, J., Dennis, M. D., Edwards, A., Parker-Holder, J., Shi, Y., Hughes, E., Lai, M., Mavalankar,
A., Steigerwald, R., Apps, C., et al. Genie: Generative interactive environments. In Forty-first
International Conference on Machine Learning, 2024.
Cocke, J. and Minsky, M. Universality of tag systems with p= 2. Journal of the ACM (JACM), 11
(1):15–20, 1964.
Colas, C., Karch, T., Sigaud, O., and Oudeyer, P.-Y. Autotelic agents with intrinsically motivated
goal-conditioned reinforcement learning: a short survey. Journal of Artificial Intelligence Research, 74:1159–1199, 2022.
Cook, M. et al. Universality in elementary cellular automata. Complex systems, 15(1):1–40, 2004.
Delétang, G., Ruoss, A., Duquenne, P.-A., Catt, E., Genewein, T., Mattern, C., Grau-Moya, J.,
Wenliang, L. K., Aitchison, M., Orseau, L., et al. Language modeling is compression. arXiv
preprint arXiv:2309.10668, 2023.
Dohmatob, E., Feng, Y., and Kempe, J. Model collapse demystified: The case of regression. Advances in Neural Information Processing Systems, 37:46979–47013, 2024.
Faldor, M., Zhang, J., Cully, A., and Clune, J. Omni-epic: Open-endedness via models of
human notions of interestingness with environments programmed in code. arXiv preprint
arXiv:2405.15568, 2024.
Finzi, M., Qiu, S., Jiang, Y., Izmailov, P., Kolter, J. Z., and Wilson, A. G. From entropy to
epiplexity: Rethinking information for computationally bounded intelligence. arXiv preprint
arXiv:2601.03220, 2026.
Gaven, L., Carta, T., Romac, C., Colas, C., Lamprier, S., Sigaud, O., and Oudeyer, P.-Y. Magellan:
Metacognitive predictions of learning progress guide autotelic llm agents in large goal spaces. In
International Conference on Machine Learning, pp. 18920–18953. PMLR, 2025.
16

## Page 17

Ha, D. and Schmidhuber, J. Recurrent world models facilitate policy evolution. Advances in neural
information processing systems, 31, 2018.
Hazan, E., Kakade, S., Singh, K., and Van Soest, A. Provably efficient maximum entropy exploration. In International Conference on Machine Learning, pp. 2681–2691. PMLR, 2019.
Herrmann, V., Alcaide, E., Wand, M., and Schmidhuber, J. Multiple token divergence: Measuring
and steering in-context computation density. arXiv preprint arXiv:2512.22944, 2025a.
Herrmann, V., Csordás, R., and Schmidhuber, J. Measuring in-context computation complexity
via hidden state prediction. In Proceedings of the 42nd International Conference on Machine
Learning, volume 267 of Proceedings of Machine Learning Research. PMLR, 13–19 Jul 2025b.
Hughes, E., Dennis, M., Parker-Holder, J., Behbahani, F., Mavalankar, A., Shi, Y., Schaul, T., and
Rocktäschel, T. Position: open-endedness is essential for artificial superhuman intelligence. In
Proceedings of the 41st International Conference on Machine Learning, pp. 20597–20616, 2024.
Hutter, M. Universal artificial intelligence: Sequential decisions based on algorithmic probability.
Springer Science & Business Media, 2005.
Itti, L. and Baldi, P. F. Bayesian surprise attracts human attention. In Advances in Neural Information
Processing Systems (NIPS) 19, pp. 547–554. MIT Press, Cambridge, MA, 2005.
Jansma, A. and Hoel, E. Engineering emergence. arXiv preprint arXiv:2510.02649, 2025.
Kanitscheider, I., Huizinga, J., Farhi, D., Guss, W. H., Houghton, B., Sampedro, R., Zhokhov, P.,
Baker, B., Ecoffet, A., Tang, J., et al. Multi-task curriculum learning in a complex, visual, hardexploration domain: Minecraft. arXiv preprint arXiv:2106.14876, 2021.
Kompella, V. R., Stollenga, M., Luciw, M., and Schmidhuber, J. Continual curiosity-driven skill
acquisition from high-dimensional video inputs for humanoid robots. Artificial Intelligence, 247:
313–335, 2017.
Koppel, M. Complexity, depth, and sophistication. Complex Systems, 1(6):1087–1091, 1987.
Lehman, J. and Stanley, K. O. Beyond open-endedness: Quantifying impressiveness. In Artificial
Life Conference Proceedings, pp. 75–82. MIT Press, 2012.
Levin, L. A. Randomness conservation inequalities; information and independence in mathematical
theories. Information and Control, 61(1):15–37, 1984.
Li, M. and Vitányi, P. M. B. An introduction to Kolmogorov complexity and its applications. In van
Leeuwen, J. (ed.), Handbook of Theoretical Computer Science, pp. 188–254. Elsevier Science
Publishers B.V., 1990.
Lin, Z., Gou, Z., Gong, Y., Liu, X., Xu, R., Lin, C., Yang, Y., Jiao, J., Duan, N., Chen, W., et al.
Not all tokens are what you need for pretraining. Advances in Neural Information Processing
Systems, 37:29029–29063, 2024.
Meulemans, A., Nasser, R., Wołczyk, M., Weis, M. A., Kobayashi, S., Richards, B., Lajoie, G.,
Steger, A., Hutter, M., Manyika, J., et al. Embedded universal predictive intelligence: a coherent
framework for multi-agent learning. arXiv preprint arXiv:2511.22226, 2025.
Müller, M. Stationary algorithmic probability. Theoretical Computer Science, 411(1):113–130,
2010.
Müller, U. Brainfuck–an eight-instruction turing-complete programming language. Available at the
Internet address http://en. wikipedia. org/wiki/Brainfuck, 1993.
Mutti, M. Unsupervised reinforcement learning via state entropy maximization. PhD thesis, alma,
Marzo 2023.
Oudeyer, P.-Y., Kaplan, F., and Hafner, V. F. Intrinsic motivation systems for autonomous mental
development. IEEE Transactions on Evolutionary Computation, 11(2):265–286, 2007.
17

## Page 18

Pathak, D., Agrawal, P., Efros, A. A., and Darrell, T. Curiosity-driven exploration by self-supervised
prediction. In International conference on machine learning, pp. 2778–2787. PMLR, 2017.
Pathak, D., Gandhi, D., and Gupta, A. Self-supervised exploration via disagreement. In Chaudhuri,
K. and Salakhutdinov, R. (eds.), Proceedings of the 36th International Conference on Machine
Learning, volume 97 of Proceedings of Machine Learning Research, pp. 5062–5071. PMLR,
09–15 Jun 2019. URL https://proceedings.mlr.press/v97/pathak19a.html.
Post, E. L. Formal reductions of the general combinatorial decision problem. American journal of
mathematics, 65(2):197–215, 1943.
Pugh, J. K., Soros, L. B., and Stanley, K. O. Quality diversity: A new frontier for evolutionary
computation. Frontiers in Robotics and AI, 3:202845, 2016.
Rissanen, J. Modeling by shortest data description. Automatica, 14(5):465–471, 1978.
Sancaktar, C., Blaes, S., and Martius, G. Curious exploration via structured world models yields
zero-shot object manipulation. Advances in Neural Information Processing Systems, 35:24170–
24183, 2022.
Schmidhuber, J. Making the world differentiable: On using fully recurrent self-supervised neural networks for dynamic reinforcement learning and planning in non-stationary environments.
Technical Report FKI-126-90, Institut für Informatik, Technische Universität München, February
1990. (In November there appeared a revised and extended version.).
Schmidhuber, J. A possibility for implementing curiosity and boredom in model-building neural
controllers. In Meyer, J. A. and Wilson, S. W. (eds.), Proc. of the International Conference on
Simulation of Adaptive Behavior: From Animals to Animats, pp. 222–227. MIT Press/Bradford
Books, 1991a.
Schmidhuber, J. Curious model-building control systems. In Proceedings of the International Joint
Conference on Neural Networks, Singapore, volume 2, pp. 1458–1463. IEEE press, 1991b.
Schmidhuber, J. A possibility for implementing curiosity and boredom in model-building neural
controllers. 1991c.
Schmidhuber, J.
What’s interesting?
Technical Report IDSIA-35-97, IDSIA, 1997.
ftp://ftp.idsia.ch/pub/juergen/interest.ps.gz; extended abstract in Proc. Snowbird’98, Utah, 1998;
see also ?.
Schmidhuber, J. Artificial curiosity based on discovering novel algorithmic predictability through
coevolution. In Proceedings of the 1999 congress on evolutionary computation-cec99 (cat. no.
99th8406), volume 3, pp. 1612–1618. IEEE, 1999.
Schmidhuber, J. The speed prior: a new simplicity measure yielding near-optimal computable
predictions. In International conference on computational learning theory, pp. 216–228. Springer,
2002.
Schmidhuber, J. Exploring the predictable. In Advances in evolutionary computing: theory and
applications, pp. 579–612. Springer, 2003.
Schmidhuber, J. Developmental robotics, optimal artificial curiosity, creativity, music, and the fine
arts. Connection Science, 18(2):173–187, 2006.
Schmidhuber, J. Driven by compression progress: A simple principle explains essential aspects of
subjective beauty, novelty, surprise, interestingness, attention, curiosity, creativity, art, science,
music, jokes. In Pezzulo, G., Butz, M. V., Sigaud, O., and Baldassarre, G. (eds.), Anticipatory
Behavior in Adaptive Learning Systems. From Psychological Theories to Artificial Cognitive Systems, volume 5499 of LNCS, pp. 48–76. Springer, 2009.
Schmidhuber, J. Formal theory of creativity, fun, and intrinsic motivation (1990-2010). IEEE
Transactions on Autonomous Mental Development, 2(3):230–247, 2010. ISSN 1943-0604. doi:
10.1109/TAMD.2010.2056368.
18

## Page 19

Schmidhuber, J. On learning to think: Algorithmic information theory for novel combinations of reinforcement learning controllers and recurrent neural world models. Preprint arXiv:1511.09249,
2015.
Sekar, R., Rybkin, O., Daniilidis, K., Abbeel, P., Hafner, D., and Pathak, D. Planning to explore
via self-supervised world models. In III, H. D. and Singh, A. (eds.), Proceedings of the 37th
International Conference on Machine Learning, volume 119 of Proceedings of Machine Learning
Research, pp. 8583–8592. PMLR, 13–18 Jul 2020. URL https://proceedings.mlr.
press/v119/sekar20a.html.
Shumailov, I., Shumaylov, Z., Zhao, Y., Papernot, N., Anderson, R., and Gal, Y. Ai models collapse
when trained on recursively generated data. Nature, 631(8022):755–759, 2024.
Shyam, P., Jaśkowski, W., and Gomez, F. Model-based active exploration. In International conference on machine learning, pp. 5779–5788. PMLR, 2019.
Solomonoff, R. J. A formal theory of inductive inference. part i. Information and control, 7(1):
1–22, 1964.
Storck, J., Hochreiter, S., and Schmidhuber, J. Reinforcement driven information acquisition in nondeterministic environments. In Proceedings of the International Conference on Artificial Neural
Networks, Paris, volume 2, pp. 159–164. EC2 & Cie, 1995.
Stout, A. and Barto, A. G. Competence progress intrinsic motivation. In 2010 IEEE 9th International
Conference on Development and Learning, pp. 257–262. IEEE, 2010.
Sun, Y., Gomez, F., and Schmidhuber, J. Planning to be surprised: Optimal bayesian exploration in
dynamic environments. In International conference on artificial general intelligence, pp. 41–51.
Springer, 2011.
Sutton, R. S. Integrated modeling and control based on reinforcement learning and dynamic
programming. In Neural Information Processing Systems, 1990. URL https://api.
semanticscholar.org/CorpusID:62620110.
Tang, H., Houthooft, R., Foote, D., Stooke, A., Xi Chen, O., Duan, Y., Schulman, J., DeTurck, F.,
and Abbeel, P. # exploration: A study of count-based exploration for deep reinforcement learning.
Advances in neural information processing systems, 30, 2017.
Tishby, N. and Zaslavsky, N. Deep learning and the information bottleneck principle. 2015 IEEE
Information Theory Workshop (ITW), 2015.
Vereshchagin, N. and Shen, A. Algorithmic statistics: forty years later. In Computability and
Complexity: Essays Dedicated to Rodney G. Downey on the Occasion of His 60th Birthday, pp.
669–737. Springer, 2016.
Wallace, C. S. and Boulton, D. M. An information measure for classification. The Computer Journal,
11(2):185–194, 1968.
Wang, H. Tag systems and lag systems. Mathematische Annalen, 152(1):65–74, 1963.
Wang, Y., Kordi, Y., Mishra, S., Liu, A., Smith, N. A., Khashabi, D., and Hajishirzi, H. Selfinstruct: Aligning language models with self-generated instructions. In Proceedings of the 61st
annual meeting of the association for computational linguistics (volume 1: long papers), pp.
13484–13508, 2023.
Wolfram, S. Statistical mechanics of cellular automata. Reviews of modern physics, 55(3):601,
1983.
Zelikman, E., Wu, Y., Mu, J., and Goodman, N. D. Star: Self-taught reasoner bootstrapping reasoning with reasoning. In Proc. the 36th International Conference on Neural Information Processing
Systems, volume 1126, 2024.
Zhang, J., Lehman, J., Stanley, K. O., and Clune, J. Omni: Open-endedness via models of
human notions of interestingness. ArXiv, abs/2306.01711, 2023. URL https://api.
semanticscholar.org/CorpusID:259064135.
19

## Page 20

A

M ATHEMATICAL P ROOFS

We start with some preliminaries. From Equations (2) and (3), we learn that the number of strings
with a profile O(C(P ) + log nP )-close to the given profile P is
2kP −mP +O(log nP ) .

(7)

Here, we set ϵ to be a small constant value, which also justifies replacing mP (ϵ), as defined
by Vereshchagin & Shen (2016) for technicalities of their proof, with mP .
A partial profile P̂ characterizes sets containing a
certain x, up to—but not including—complexity t.
It is described by the values

Log-Size

P̂

P

n̂

n̂ := min{r | (0, r) ∈ P̂ },

k̂ − m̂

k̂ := min{r + s | (s, r) ∈ P̂ }, and
m̂ := min{r | (r, k̂ − r) ∈ P̂ },

with 0 < m̂ < t ≤ k̂ < n̂. We want to quantify
how many strings there are for any possible continuation of the partial profile P̂ beyond t to a full profile
P ⊃ P̂ with {(i, j) ∈ P ∀i < t} = P̂ . For all these
profiles P , nP = n̂, since the start of the profile is
P̂ . For the continuations, we distinguish two differm̂
t
k̂ Complexity
ent scenarios: Either there is no further drop after P̂
(the blue trajectory in Figure 8), or there is at least
one more drop (the green trajectories in the same fig- Figure 8: Continuation of profile P̂ with no
ure). Let’s start with the no-further-drop case, where further drop (blue), and all possible continuprogress stops before t. Here, the values n̂, k̂ and ations with m ≥ t (green).
m̂ characterize also the full profile. This means the
number of strings that follow profile P̂ with no further drops is, according to Equation 7,
Nstop := 2k̂−m̂+O(log n̂) .
Defining the constant gstop := 2O(log n̂) , we write this as
Nstop = gstop 2k̂−m̂ .

(8)

The constant gstop has a specific value, associated with the number of strings having a profile with
the last drop set by m̂ and k̂.
If there is at least one more drop, the number of strings with a certain profile depends on the exact
position of the last drop, characterized by k and m. Since in this case, the complexity m of the
last drop is at least t, we describe further drop condition as “m ≥ t”. The total number of strings
following profile P̂ and then exhibiting a further drop is the sum of strings with a particular drop
position, summed over all possible drop positions:
Ndrop :=

k̂−1
X k̂−1
X

2k−m+O(log n̂) .

m=t k=m

The outer sum enumerates the position of the drops along the complexity axis, the inner sum
the size of the drop along the log-size axis. We again re-write this using a constant gdrop :=
Pk̂−1 Pk̂−1 O(log n̂)
= 2O(log n̂) :
m=t
k=m 2
Ndrop =

k̂−1
X k̂−1
X

2O(log n̂)

m=t k=m

= gdrop

k̂−1
X k̂−1
X

2k−m

m=t k=m

k̂−1
k̂−1
X X
m=t k=m

20

2k−m .

(9)

## Page 21

We have to consider a detail: Equation 7 does not quantify the number of strings with a profile of
that matches exactly P , but the number of strings with a profile close to P . Hence, in the sums
above, we may count the same string multiple times. However, the following Lemma shows that
this double-counting does not contribute much.
Lemma A.1. Consider the set of valid profiles with fixed n, and all allowed last drop positions
parametrized by (m, k)-tuples. There are at most O(kx2 log2 n) profiles from this set to which the
profile Px of a given string x, with nx = n, is O(C(P ) + O(log n))-close.

Proof. Let (mx , kx ) be the parameters characterizing the last drop of x’s profile Px . To be
O(C(P ) + O(log n))-close to Px , the last drop4 of any profile P has to occur within a square with a
size of exactly that precision around the point (mx , kx −mx ). There are only O(C(P )2 +O(log n)2 )
points in such a square. From the fact that P can always be represented as a list of integers not bigger
than n, it follows that C(P ) ≤ k̂ log n. Therefore, the square of acceptable positions of the last drop
contains O(kx2 log2 n) points, each with their own valid profile.

The double-counting can thus be absorbed into the polynomial constant gdrop . Also this constant has
a specific value, depending on the precise number of strings with each of the different last drops,
and the mentioned double counting. We keep the explicit constants because they can be reduced:
O(log n̂)
g
= 1, whereas in general 22O(log n̂) = 2O(log n̂)−O(log n̂) = 2O(log n̂) .
For example, gdrop
drop
Each point in a profile corresponds to a two-part description of a string. The priors introduced in
Section 4 give probabilistic weights to strings, depending on these descriptions.
A.1

L ENGTH P RIOR

For the Length Prior L (Equation 4), the probability of a string depends only on its length, i.e. on
the value n̂ of its profile P (no matter if partial or non-partial, since the length is always determined
from the start). Since all strings we are considering share the same initial partial profile P̂ , they have
the same probability, and we can base our following calculations purely on the relative number of
strings.
A.1.1

P ROOF OF P ROPOSITION 4.1( I ): P ROBABILITY OF A F URTHER D ROP
N

drop
of
Proof. The probability that after P̂ there will be a further drop is simply the fraction Ndrop +N
stop
strings exhibiting a further drop. Ndrop (Equation 9) can be simplified:

Ndrop = gdrop

k̂−1
X k̂−1
X

2k−m

m=t k=m



= gdrop 2k̂−t+1 − k̂ + t − 2



= 2O(log n̂) 2k̂−t

(10)

Ndrop ≈ gdrop 2k̂−t+1 .

(11)

For k̂ − t ≫ 0, we can approximate

4
The drop has to be of size Ω(C(P ) + log n). We are always assuming drop sizes that are more than
logarithmic.

21

## Page 22

With that, we can calculate the probability of a further drop:
pL (m ≥ t | P̂ ) =
=
=

Ndrop
Ndrop + Nstop
1
N

stop
1 + Ndrop

1
O(log n̂) k̂−m̂
1 + 22O(log n̂) 22k̂−t
−(t−m̂)+O(log n̂)

=2

(12)

It diminishes exponentially as the gap between the complexity of the last observed drop m̂ and the
observation cutoff t grows.
P ROBABILITY OF S PECIFIC D ROP P OSITION , G IVEN m ≥ t

A.1.2

Given P̂ and m ≥ t, the number of strings with a
profile where the last drop occurs at a specific complexity m∗ is
k̂−1
X
X k̂−1

Log-Size
observed:

expected:

1[m = m∗ ]2k−m+O(log n̂)

m=t k=m

=

k̂−1
X

∗

2k−m +O(log n̂)

k=m∗
∗

= 2k̂−m +O(log n̂) .

(13)
Complexity

The probability of this drop position is hence
∗

pL (m = m∗ | P̂ , m ≥ t) =

2k̂−m +O(log n̂)
Ndrop
∗

=

2k̂−m +O(log n̂)

Expected values, given m ≥ t

2k̂−t+O(log n̂)
∗

= 2t−m +O(log n̂) . (14)

Figure 9: Expected continuation of profile P̂
under the Length Prior, assuming the exisThis shows that the probability of the last drop oc- tence of a further drop.
curring at m∗ decays exponentially as m∗ moves
away from the current threshold t. We now perform a parallel derivation for the final complexity k ∗ .
The number of strings with a specific complexity k ∗ , given P̂ and m ≥ t, is
k̂−1 k̂−1
X
X

∗

1[k = k ]2

k−m+O(log n̂)

m=t k=m

=

∗
k
X

∗

2k −m+O(log n̂)

m=t
∗

= 2k −t+O(log n̂) ,

(15)

and the probability of this complexity is
∗

pL (k = k ∗ | P̂ , m ≥ t) =

2k −t+O(log n̂)
Ndrop
∗

=

2k −t+O(log n̂)

2k̂−t+O(log n̂)
∗
= 2k −k̂+O(log n̂) .
These results are visualized in Figure 9.
22

(16)

## Page 23

A.1.3

P ROOF OF P ROPOSITION 4.1( II ): E XPECTED VALUES , G IVEN m ≥ t

Proof. Now we calculate the expected values of m and k under the Length Prior, under the condition
of a further drop m ≥ t. For that, we first compute the sums of the number of strings with a certain
profile, multiplied with the respective value of m and k:

ML := gdrop

k̂−1
X k̂−1
X

m2k−m

m=t k=m



k̂−t+1

= gdrop 2


1 2
2
−k̂ − 3k̂ + t − t − 4 ,
(t + 1) − 2k̂ +
2

(17)

and
KL := gdrop

k̂−1
k̂−1
X X

k2k−m

m=t k=m



k̂−t+1

= gdrop 2




 1
2
2
−k̂ + k̂ + t − 5t + 8
k̂ − 2 +
2

(18)

For k̂ − t ≫ 0, these values simplify to
ML ≈ gdrop 2k̂−t+1 (t + 1) ,

(19)



KL ≈ gdrop 2k̂−t+1 k̂ − 2 .

(20)

and

The expected values are then, using Equation 11,
Ex∼L [m | P̂ , m ≥ t] =
≈

ML
Ndrop
gdrop 2k̂−t+1 (t + 1)

gdrop 2k̂−t+1
= t + 1,

(21)

and
Ex∼L [k | P̂ , m ≥ t] =
≈

KL
Ndrop


gdrop 2k̂−t+1 k̂ − 2
gdrop 2k̂−t+1

= k̂ − 2.

(22)

Under the Length Prior, further drops are most likely to occur close to the observation threshold t,
and to be small, leading to a high singleton complexity.
A.1.4

P ROOF OF P ROPOSITION 4.1( III ): E XPECTED P ROGRESS , C ONDITIONED O NLY ON P̂

Proof. Observing the partial profile P̂ , the difference in complexity between the last observed drop
at m̂, and the expected last drop is


Ex∼L [m | P̂ ] − m̂ = m̂ 1 − pL (m ≥ t | P̂ ) + Ex∼L [m | P̂ , m ≥ t] pL (m ≥ t | P̂ ) − m̂


= pL (m ≥ t | P̂ ) Ex∼L [m | P̂ , m ≥ t] − m̂ .
(23)

23

## Page 24

Since the second factor (the complexity difference) is at most linear in k̂, it is dominated by the
2O(log n̂) of the probability, and thus, with Equations 12 and 21,
Ex∼L [m | P̂ ] − m̂ = 2−(t−m̂)+O(log n̂) .

(24)

The expected compression progress, relative to k̂, is


k̂ − Ex∼L [k | P̂ ] = k̂ − k̂ 1 − pL (m ≥ t | P̂ ) − Ex∼L [k | P̂ , m ≥ t] pL (m ≥ t | P̂ )


= pL (m ≥ t | P̂ ) k̂ − Ex∼L [k | P̂ , m ≥ t] ,
(25)
and again, with Equations 12 and 22,
k̂ − Ex∼L [k | P̂ ] = 2−(t−m̂)+O(log n̂) .

A.1.5

(26)

P ROBABILITY OF A D ROP W ITHIN A G IVEN W INDOW

We do not only care about the total future compression potential of a string, but perhaps even more
about the near-term potential. To study this, we define the interval d := {t, . . . , t + ∆c − 1}, demarcating a specific window of interest (the green shaded
area in Figure 10). We want to establish the probability of a drop happening within d, and the expected
compression progress within the interval.

Log-Size

P̂

Δc
P

n̂
k̂ − m̂

Since so far, we only cared about the indefinite future, we were able to only rely on the properties associated with the last drop. But now we care about
any drop within d. This requires some additional
care.
m̂

Apart from the case where the observed drop defined
by m̂ and k̂ remains the last one, we distinguish three
more scenarios:

Figure 10: Continuation of profile P̂ . In
blue, continuation with no further drop. In
green, continuations with their last drop
within ∆c after t. In red, continuations that
have their last drop after the interval, and
cannot have any drop within the interval. In
yellow, continuations that have their last drop
after the interval, but may have another drop
within the interval.

• Drop profiles (Green): The last drop occurs
within the window d.
• Void profiles (Red): The last drop occurs after
t + ∆c, but the drop is too shallow to allow any
intermediate drops within d.
• Perhaps profiles (Yellow): The last drop occurs
after the window, but the complexity gap is large
enough that a preceding drop could exist within d.

The number of strings in the “drop” is, defining g(d)drop :=
N (d)drop := g(d)drop

t+∆c−1
X k̂−1
X
m=t



= g(d)drop 2

k̂ Complexity

t

Pt+∆c−1 Pk̂−1
m=t

O(log n̂)
= 2O(log n̂)
k=m 2

2k−m

k=m

k̂−t+1

− 2k̂−t−∆c+1 − ∆c

= 2k̂−t+O(log n̂) − 2k̂−t−∆c+O(log n̂) ,


(27)

which for k̂ − t ≫ 0 can be simplified to

N (d)drop ≈ g(d)drop 1 − 2−∆c 2k̂−t .
24

(28)

## Page 25

Defining g(d)void and g(d)perhaps equivalently, we get
k̂−1
X

N (d)void := gvoid (d)

2k̂−1−m

m=t+∆c



= gvoid (d) 2k̂−t−∆c − 1



= 2k̂−t−∆c+O(log n̂)

(29)

and
k̂−2
X

N (d)perhaps := g(d)perhaps

k̂−2
X

2k−m

m=t+∆c k=m



= g(d)perhaps 2k̂−t−∆c + ∆c − k̂ + t − 1



= 2k̂−t−∆c+O(log n̂) .

(30)

Recall the value Ndrop defined in Equation 9, that quantifies all strings with a drop after P̂ . The
number of strings with a drop within d is lower bounded by Ndrop − (N (d)void + N (d)perhaps ) and
upper bounded by Ndrop − N (d)void . This allows us to bound the probability:
Ndrop − N (d)void
Ndrop − (N (d)void + N (d)perhaps )
≤ pL (drop within d | P̂ ) ≤
Ndrop + Nstop
Ndrop + Nstop

(31)

Notice that, due to the O(log n̂)-term in the exponent,
N (d)void + N (d)perhaps = 2k̂−t−∆c+O(log n̂) = N (d)void .

(32)

Hence,
pL (drop within d | P̂ ) =
=

Ndrop − N (d)void
Ndrop + Nstop
2O(log n̂) 2k̂−t − 2O(log n̂) 2k̂−t−∆c

2O(log n̂) 2k̂−t + 2O(log n̂) 2k̂−m̂

=2
1 − 2−∆c .
m̂−t+O(log n̂)

(33)

We can see that the probability of a further drop is highly concentrated close to t, and intervals of larger size ∆c increase the probability by an exponentially vanishing amount. Furthermore, since the probability of the last drop occurring within d is pL (last drop within d | P̂ ) =
Ndrop −(N (d)void +N (d)perhaps )
, it follows that, up to the usual logarithmic precision in the exponents,
Ndrop +Nstop
pL (last drop within d | P̂ ) = pL (drop within d | P̂ ).

(34)

This means that the profiles with the last drop within d dominate the probability of having any drop
within d.
A.1.6

E XPECTED P ROGRESS W ITHIN A G IVEN W INDOW

Similarly to Sections A.1.3 and A.1.4, we can calculate the expected compression progress within
d. Again, we start with the expected value for k, given that the last drop is within the interval d. The
weighted number of corresponding strings is
KL (d) := g(d)drop

t+∆c−1
X k̂−1
X
m=t

k2k−m

k=m

∆c
= g(d)drop (k̂ − 2)(2k̂−t+1 − 2k̂−t−∆c+1 ) + g(d)drop
(5 − 2t − ∆c),
2

KL (d) ≈ g(d)drop (k̂ − 2) 1 − 2−∆c 2k̂−t .
25

(35)
(36)

## Page 26

With that, the expected value for k, assuming that the last drop happens within d and using Equation 28, is
Ex∼L [k | P̂ , last drop within d] =

KL (d)
≈ k̂ − 2.
N (d)drop

(37)

From Equation 34 it follows that also
Ex∼L [k | P̂ , drop within d] ≈ k̂ − 2.
Now we can compute the expected compression progress within d. Let k<t+∆c be the complexity
of the last drop before t + ∆c (but not necessarily the last drop of the whole profile). That means,
k<t+∆c represents the “achieved complexity” within the window, regardless of whether the string
eventually becomes even simpler later in the profile. Then,



k̂ − Ex∼L [k<t+∆c | P̂ ] = pL (drop within d | P̂ ) k̂ − Ex∼L [k | P̂ , drop within d]

≈ 2m̂−t+O(log n̂) 1 − 2−∆c .
A.2

(38)

A LGORITHMIC P RIOR

The Length Prior from the previous section has the property that all strings of length n̂ have the same
probability. This is not the case for the Algorithmic Prior M (Equation 5): Here, the probability of a
string is determined by its complexity, i.e. the value k of its profile P . Nevertheless, we can proceed
in a manner similar to before.
A.2.1

P ROOF OF P ROPOSITION 4.2( I ): P ROBABILITY OF F URTHER D ROP

Proof. Instead of simply counting strings, we weigh each string with its prior probability. The
unnormalized statistical weight of profiles with no further drop under the Algorithmic Prior M is
M
:= 2k̂−m̂+O(log n̂) 2−k̂
Zstop

= 2O(log n̂) 2−m̂
= gstop 2−m̂ .

(39)

With at least one more drop, the weighted number of strings is
M
:=
Zdrop

k̂−1
X k̂−1
X

2k−m+O(log n̂) 2−k

m=t k=m

= gdrop

k̂−1 X
k̂−1
X

2−m

m=t k=m

= gdrop





k̂ − t − 1 21−t + 21−k̂

= 2−t+O(log n̂) + 2−k̂+O(log n̂)

(40)



M
Zdrop
≈ gdrop k̂ − t − 1 21−t .

(41)

For k̂ ≫ t, this is

26

## Page 27

This yields the probability of a further drop
1

pM (m ≥ t | P̂ ) =

ZM

1 + Z stop
M

drop

=

=

1
O(log n̂)
−m̂
1 + 22O(log n̂) k̂−t−1221−t +21−k̂
((
)
)

1
2−m̂+O(log n̂)
1 + 2−t+O(log
n̂) +2−k̂+O(log n̂)

.

(42)

Here, we have a dependence on k̂ in the denominator, which does not exist for the Length Prior
(compare Equation 12). However, this dependence vanishes for k̂ − t ≫ 0:
1

pM (m ≥ t | P̂ ) =

ZM

1 + Z stop
M

drop

≈

1
−m̂+O(log n̂)
1 + 22−t+O(log n̂)
−(t−m̂)+O(log n̂)

=2

A.2.2

(43)

P ROBABILITY OF S PECIFIC D ROP P OSITION , G IVEN m ≥ t

Given P̂ and m ≥ t, the number of strings with a
profile where the last drop occurs at a specific complexity m∗ , weighted by the Algorithmic Prior, is:
k̂−1
X k̂−1
X

Log-Size
observed:

expected:

1[m = m∗ ]2k−m+O(log n̂) 2−k

m=t k=m

=

k̂−1
X

∗

2−m +O(log n̂)

k=m∗
−m∗ +O(log n̂)

=2
.
(44)
The probability of this drop position is hence:
∗
2−m +O(log n̂)
pM (m = m∗ | P̂ , m ≥ t) =
M
Zdrop

Complexity

∗

=

2−m +O(log n̂)
2−t+O(log n̂) + 2−k̂+O(log n̂)

. (45)

Expected values, given m ≥ t

For k̂ − t ≫ 0, this simplifies to

Figure 11: Expected continuation of profile
∗
pM (m = m∗ | P̂ , m ≥ t) ≈ 2t−m +O(log n̂) , (46) P̂ under the Algorithmic Prior, assuming the
which matches the Length Prior result in Equa- existence of a further drop.
tion 14.
In contrast, the weighted number of strings with a specific complexity k ∗ , given P̂ and m ≥ t, is:
2O(log n̂)

k̂−1 k̂−1
X
X

1[k = k ∗ ]2k−m 2−k

m=t k=m
O(log n̂)

=2

∗
k
X

2−m

m=t
∗

= 2−t+O(log n̂) − 2−k +O(log n̂) .
27

(47)

## Page 28

The probability of this complexity is:
∗

2−t+O(log n̂) − 2−k +O(log n̂)

pM (k = k ∗ | P̂ , m ≥ t) =

2−t+O(log n̂) + 2−k̂+O(log n̂)

.

(48)

For k̂ − t ≫ 0, this yields:
∗

pM (k = k ∗ | P̂ , m ≥ t) ≈ 1 − 2t−k +O(log n̂) .

(49)

Unlike the Length Prior (Equation 16, Figure 9), where the distribution of k vanishes exponentially
as it moves away from k̂, the Algorithmic Prior results in a distribution that is nearly uniform for
k ∗ ≫ t (see Figure 11).
A.2.3

P ROOF OF P ROPOSITION 4.2( II ): E XPECTED VALUES , G IVEN m ≥ t

Probabilistically weighted sums of the number of strings with a certain profile, multiplied with the
respective value of m and k:

MM := gdrop

k̂−1
X
X k̂−1

m2−m

m=t k=m

= gdrop
KM := gdrop





(k̂ − t − 1)(2t + 2) − 4 2−t + (2k̂ + 6)2−k̂

k̂−1
X
X k̂−1

(50)

k2−m

m=t k=m

= gdrop





(k̂ − t − 1)(k̂ + t) − 2 2−t + (2k̂ + 2)2−k̂

(51)

For k̂ − t ≫ 0, these values simplify to
MM ≈ gdrop (k̂ − t − 1)(2t + 2)2−t ,
−t

KM ≈ gdrop (k̂ − t − 1)(k̂ + t)2 .

(52)
(53)

The expected values are then, using Equation 41
Ex∼M [m | P̂ , m ≥ t] =
≈

MM
M
Zdrop
gdrop (k̂ − t − 1)(2t + 2)2−t


gdrop k̂ − t − 1 21−t

= t + 1,
KM
Ex∼M [k | P̂ , m ≥ t] = M
Zdrop
≈

gdrop (k̂ − t − 1)(k̂ + t)2−t


gdrop k̂ − t − 1 21−t

=

k̂ + t
.
2

(54)

(55)

Here, the approximate uniformity from Equation 49 comes to bear: The expectation fo k is significantly lower compared to the Length Prior (compare Equation 22).
28

## Page 29

A.2.4

P ROOF OF P ROPOSITION 4.2 ( III ): E XPECTED P ROGRESS , C ONDITIONED O NLY ON P̂

Proof. Nevertheless, just as with the Length Prior, the expected progress, conditioned only on P̂ is
dominated by the drop probability:
Ex∼M [m | P̂ ] − m̂ ≈ 2−(t−m̂)+O(log n̂) ,

(56)

k̂ − Ex∼M [k | P̂ ] ≈ 2−(t−m̂)+O(log n̂) .

(57)

and

A.2.5

P ROBABILITY OF A D ROP W ITHIN A G IVEN W INDOW

Analogously to the Length Prior (Section A.1.5), we calculate the weight of the three cases:
Z(d)M
drop := g(d)drop

t+∆c−1
X k̂−1
X
m=t

= g(d)drop 2

−t+1

2−m

k=m





1 − 2−∆c (k̂ − t − 1) + ∆c2−∆c

= 2−t+O(log n̂) − 2−t−∆c+O(log n̂)

−t+1
Z(d)M
1 − 2−∆c (k̂ − t)
drop ≈ g(d)drop 2
k̂−1
X

Z(d)M
void := gvoid (d)

(58)
(59)

2−m−1

m=t+∆c



= gvoid (d) 2−t−∆c − 2−k̂



= 2−t−∆c+O(log n̂) − 2−k̂+O(log n̂)
k̂−2
X

Z(d)M
perhaps := g(d)perhaps

k̂−2
X

(60)

2−m

m=t+∆c k=m



= g(d)perhaps (k̂ − t − ∆c − 2)2−t−∆c+1 + 2−k̂+2



= 2−t−∆c+O(log n̂) + 2−k̂+O(log n̂)
Using Equation 41, we can bound the probability:


M
M
M
Zdrop
− Z(d)M
+
Z(d)
Zdrop
− Z(d)M
void
perhaps
void
≤
p
(drop
within
d
|
P̂
)
≤
M
M + ZM
M + ZM
Zdrop
Z
stop
stop
drop

(61)

(62)

And again, due to the O(log n̂)-term in the exponent,
M
−t−∆c+O(log n̂)
Z(d)M
− 2−k̂+O(log n̂) = Z(d)M
void + Z(d)perhaps = 2
void .

(63)

Hence,
pM (drop within d | P̂ ) =

M
Zdrop
− Z(d)M
void
M + ZM
Zdrop
stop

= 2O(log n̂)

2−t + 2−k̂ − 2−t−∆c + 2−k̂

2−t + 2−k̂ + 2−m̂

2−t+O(log n̂) 1 − 2−∆c + 2−k̂+O(log n̂)


=
,
2O(log n̂) 2−t + 2−k̂ + 2−m̂

29

(64)

## Page 30

and for k̂ − t ≫ 0,

2−t+O(log n̂) 1 − 2−∆c
pM (drop within d | P̂ ) ≈ −t+O(log n̂)
2
+ 2−m̂+O(log n̂)

−(t−m̂)+O(log n̂)
=2
1 − 2−∆c .

(65)

Also here, larger values of ∆c contribute only by an exponentially vanishing amount. It again
follows that
pM (last drop within d | P̂ ) = pM (drop within d | P̂ ).

A.2.6

(66)

E XPECTED P ROGRESS W ITHIN A G IVEN W INDOW

Same procedure as Section A.1.6: The weighted number of corresponding strings is

KM (d) := g(d)drop

t+∆c−1
X k̂−1
X
m=t

k2−m

k=m



1 − 2−∆c (k̂ + t)(k̂ − t − 1) + 2−∆c (∆c + 2)(∆c + 1) − 2 ,

KM (d) ≈ g(d)drop 2−t 1 − 2−∆c (k̂ + t)(k̂ − t).
(67)
= g(d)drop 2

−t



The expected value for k, assuming that the last drop happens within d and using Equation 59, is

Ex∼M [k | P̂ , last drop within d] =

KM (d)
k̂ + t
.
≈
M
2
Z(d)drop

(68)

From Equation 66 it follows that

Ex∼M [k | P̂ , drop within d] ≈

k̂ + t
,
2

(69)

and



k̂ − Ex∼M [k<t+∆c | P̂ ] = pM (drop within d | P̂ ) k̂ − Ex∼M [k | P̂ , drop within d]

≈ 2−(t−m̂)+O(log n̂) 1 − 2−∆c .
(70)

A.3

C OMPARISON B ETWEEN L ENGTH AND A LGORITHMIC P RIOR

The analytic forms of the further drop probability (Equations 12 and 43), as well as the expected
progress (Equations 26 and 57) are identical for Length and Algorithmic Prior. However, we can
show that there is in fact a difference between the two priors.
30

## Page 31

A.3.1

P ROOF OF P ROPOSITION 4.3( I ): R ATIO OF D ROP P ROBABILITIES

Proof. Using Equations 8, 11, 39, and 41, we can calculate the ratio of the drop probabilities:
M
Zdrop
(Ndrop + Nstop )


M + ZM
pL (m ≥ t | P̂ )
Ndrop Zdrop
stop




gdrop k̂ − t − 1 21−t gdrop 2k̂−t+1 + gstop 2k̂−m̂




=
gdrop 2k̂−t+1 gdrop k̂ − t − 1 21−t + gstop 2−m̂


k̂ − t − 2 gstop 2k̂−t−m̂+1


=1+
gdrop k̂ − t − 1 2k̂−2t+2 + gstop 2k̂−t−m̂+1

pM (m ≥ t | P̂ )

=

=1+

=1+

g
1 + gdrop
stop



k̂ − t − 2

k̂ − t − 1 2−(t−m̂−1)

k̂ − t − 2
1 + 2−(t−m̂)+O(log n̂)

(71)

For t − m̂ ≫ log n̂, this simplifies to
pM (m ≥ t | P̂ )
pL (m ≥ t | P̂ )

≈ k̂ − t − 1.

(72)

This result implies that the future drop probability under the Algorithmic Prior is higher than under
the Length Prior by a factor approximately linear in the complexity gap k̂ − t.
A.3.2

P ROOF OF P ROPOSITION 4.3( II ): R ATIO OF C OMPRESSION P ROGRESS

Proof. The ratio of expected compression progress is derived by combining the ratio of discovery
probabilities with the ratio of conditional gains:


p
(m
≥
t
|
P̂
)
k̂
−
E
[k
|
P̂
,
m
≥
t]
M
x∼M
k̂ − Ex∼M [k | P̂ ]

 .
(73)
=
k̂ − Ex∼L [k | P̂ ]
pL (m ≥ t | P̂ ) k̂ − Ex∼L [k | P̂ , m ≥ t]
Assuming k̂ − t ≫ 0 and t − m̂ ≫ log n̂, we substitute the results from Equations 22, 55, and 72:


1


k̂
−
k̂
+
t
2
k̂ − Ex∼M [k | P̂ ]


≈ k̂ − t − 1
k̂ − Ex∼L [k | P̂ ]
k̂ − k̂ − 2


1
=
k̂ − t − 1 k̂ − t .
(74)
4
Thus, the expected compression progress under the Algorithmic Prior is larger than under the Length
Prior by a factor that is approximately quadratic in the remaining complexity gap k̂ − t.
A.4

S PEED P RIOR

The Speed Prior (Equation 6) assesses the probability of a string based on both the length and the
log runtime of programs computing that string. Using the Px ↔ Dx correspondence (Equation 1),
we can convert the value m into a (extremely fast-growing) runtime, which is punished by the Speed
Prior. For any sufficiently large value i, log BB(i)/ log BB(i + 1) ≈ 0.
31

## Page 32

A.4.1

P ROOF OF P ROPOSITION 4.4( I ): P ROBABILITY OF F URTHER D ROP

Proof. Unnormalized statistical weight of profiles with no further drop under the Speed Prior S:
S
:= 2k̂−m̂+O(log n̂) 2−k̂−log BB(m̂)
Zstop

= gstop 2−m̂−log BB(m̂)

(75)

For continuations with at least one more drop, the weight is:
S
:=
Zdrop

k̂−1
k̂−1
X X

2k−m+O(log n̂) 2−k−log BB(m)

m=t k=m

≈ gdrop

k̂−1
X

2−t−log BB(t)

k=t

= gdrop (k̂ − t)2−t−log BB(t) ,

(76)

where the approximation follows from the fact that the m = t term dominates due to the extreme
growth of BB. This yields the probability of a further drop
pS (m ≥ t | P̂ ) =

S
Zdrop
S + ZS
Zdrop
stop

gdrop (k̂ − t)2−t−log BB(t)

≈

gdrop (k̂ − t)2−t−log BB(t) + gstop 2−m̂−log BB(m̂)
≈ 0,

(77)

since t > m̂.

A.4.2

P ROBABILITIES OF S PECIFIC D ROP P OSITIONS G IVEN A F URTHER D ROP

Given P̂ and m ≥ t, we evaluate the weighted number of strings where the last drop occurs at complexity m∗ :
k̂−1
X
X k̂−1

Log-Size
observed:

expected:

1[m = m∗ ]2k−m+O(log n̂) 2−k−log BB(m)

m=t k=m
k̂−1
X

=

∗

∗

2−m −log BB(m )+O(log n̂)

k=m∗
−m∗ −log BB(m∗ )+O(log n̂)

=2

.

(78)
Complexity

The probability of this drop position, using Equation 76, is hence
∗

∗

Expected values, given m ≥ t
2−m −log BB(m )+O(log n̂)
S
Zdrop

Figure 12: Expected continuation of profile
1 if m∗ = t
≈
P̂ under the Speed Prior, assuming the exis0 otherwise.
tence of a further drop.
(79)

pS (m = m∗ | P̂ , m ≥ t) =

32

## Page 33

Similarly, the number of strings with a specific complexity k ∗ , given P̂ and m ≥ t, is
k̂−1
X k̂−1
X

1[k = k ∗ ]2k−m+O(log n̂) 2−k−log BB(m)

m=t k=m
∗

=

k
X

2−m−log BB(m)+O(log n̂)

m=t

= 2−t−log BB(t)+O(log n̂) .

(80)

The resulting probability distribution for k ∗ is approximately constant across the available range
(see Figure 12):
pS (k = k ∗ | P̂ , m ≥ t) =
A.4.3

2−t−log BB(t)+O(log n̂)
= 2O(log n̂) .
S
Zdrop

(81)

P ROOF OF P ROPOSITION 4.4( II ) & ( III ): E XPECTED VALUES

Proof. Probabilistically weighted sums of the number of strings with a certain profile, multiplied
with the respective value of m and k:
MS := gdrop

k̂−1
X k̂−1
X

m2−m−log BB(m)

m=t k=m

≈ gdrop

k̂−1
X

t2−t−log BB(t)

k=t

= gdrop t(k̂ − t)2−t−log BB(t)
KS := gdrop

k̂−1
X k̂−1
X

(82)

k2−m−log BB(m)

m=t k=m

≈ gdrop

k̂−1
X

k2−t−log BB(t)

k=t

= gdrop (k̂ − t)(k̂ + t − 1)2−t−1−log BB(t)

(83)

The expected values are then
E[m | P̂ , m ≥ t] ≈

MS
= t, and
S
Zdrop

(84)

E[k | P̂ , m ≥ t] ≈

KS
k̂ + t − 1
=
.
S
2
Zdrop

(85)

Since the probability of a further drop pS (m ≥ t | P̂ ) ≈ 0, the unconditioned expectations remain
at their observed values:
E[m | P̂ ] ≈ m̂, and E[k | P̂ ] ≈ k̂.

(86)

Consequently, the expected compression progress is 0.
Following this same logic for a finite window d, both the drop probability and the expected progress
vanish:
pS (drop within d | P̂ ) ≈ 0, and Ex∼S [k<t+∆c | P̂ ] ≈ k̂.

33

(87)
