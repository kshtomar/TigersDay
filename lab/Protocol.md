Standard experimental protocol to control for noise.
Used in the absence of more specific instructions from human.
Agents should not edit without authorization.

## Preregister

Before each run, mark down clearly the single idea being tested.
Record the date on which experiment was run.
Ask the human researcher for classification and tag.

Diagnostic - experiment is informational, never promote or tag
Method - experiment is practical, can promote or tag

Tags indicate human researcher priors on idea.
Used to build intuition and judgment over time.
From past data ([evidence](../IDEA_PRIOR_RESULTS.md)), these offer a reliable signal.
(S) should work - 1/2 success, 1/3 nothing, 1/6 failure
(M) might work - 1/3 success, 1/3 nothing, 1/3 failure
(L) long shot - 1/6 success, 1/3 nothing, 1/2 failure

Optionally include hypothesis and Elo prediction.

## Scale

Experimental scale is 5.6 million simturns at 50 sims per full search.
Full scale promotion is 44.8 million simturns at 100 sims per full search. 

Additional seeds and full scale promotion belong to the same idea and tag.

## Control

Experimental scale recipe from latest versioned release, in ai/models/manifest.
Add tested idea to that recipe.

Usually this will already have been run.
If not available, run 2 seeds then average.

## Evaluation

Evaluate with 4 opponents at 250 game pairs per match.
Games with 400 simulations, temperature 1 for 6 moves, root noise off.

Use opponents from versioned releases, the models in ai/models/manifest.
Choose opponents near to the anticipated playing strength of the experiment. These are more statistically informative.
Make sure your opponents are unrelated. For example, in distillation or finetuning, the parent is not an appropriate opponent.

## Promotion

How to know if a method is worth using?

After the first run, check gain versus control.
Thresholds for decision:
+40 promote
+10 drop

Otherwise do second run with new seed.
Average threshold for decision:
+25 promote
Else drop the idea.

If promoted, do run at full scale.
Check gain versus latest versioned release.
+0 drop
Else consider as option for versioned release.

## Noise

A run's rating has three independent sources of noise ([evidence](../SEED_NOISE_RESULTS.md)):

- **Seed: SD 17 Elo** from different training RNG seed.
- **Matchup: SD 12.5 Elo per opponent** from non transitivity against opponents.
- **Evaluation: SD 11 Elo per 500-pair match** from binomial sampling in match games.

For n seeds rated over k opponents at p pairs each:
variance = 17²/n + 12.5²/n/k + 11² × 500/n/k/p

Under default protocol that is 289 + 39 + 60 = 388, an SD of about 20 per run.
Add variance for both runs, such as the control and experiment runs.

Report uncertainty using the noise formula above, unless better measures available.

## Execution

Write a queue script that wakes agent when done.
Evaluate as soon as kernels free.

## Limitations

This protocol might not be suited for ideas linked to scale.
Noise has been measured only for curriculum at experimental scale.