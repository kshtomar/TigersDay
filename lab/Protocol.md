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

Experimental scale recipe on main.
Add tested idea to that recipe.

Usually this will already have been run.
If not available, run 2 seeds then average.

## Evaluation

Evaluate with 4 opponents at 250 game pairs per match.
Games with 400 simulations, temperature 1 for 6 moves, root noise off.

Use opponents from versioned releases, the models in ai/models/manifest.
Choose opponents near to the anticipated playing strength of the experiment. These are more statistically informative.
Make sure your opponents are unrelated. For example, in distillation or finetuning, the parent is not an appropriate opponent.
Opponents must be the same for control and experiment.

## Promotion

How to know if a method is worth using?

After the first run, compare Elo gain versus control.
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

A run's rating has three independent sources of noise, measured at 45 million simturns:

- **Seed: SD 6 Elo** from different training RNG seed.
- **Matchup: SD 7 Elo per opponent** from non transitivity against opponents.
- **Evaluation: SD 10 Elo per 500-pair match** from binomial sampling in match games.

At 5.6 million simturns, seed is 16 and matchup is 10.

Add variance for both runs, such as the control and experiment runs.
Reported automatically by experiment.py

## Execution

Commit experiment on its own branch without pushing.
Run tests on the branch.
Decide on a limit per run in hours (eg 3)
Add one line per run and launch it in the background:
python -m lab.kaggle 3 < runs.txt
Kaggle will pull from main and apply change.patch
Try to keep one Kaggle queue at a time.
Fix error on crash then run the same command again.

## Recording

```
data/experiments/
  wide-value/            idea
    README.md            preregistration then findings
    5p6m/                experiment arm
      change.patch       code diff from main (none for controls)
      520100/            seed
        run.json         run configuration
        run.log          run logs
        final.pt2        trained network
      520101/
    44p8m/
```

Write preregistration into README.md
Commit with findings. Push only on human approval.

## Limitations

This protocol might not be suited for ideas linked to scale.
Noise has been measured only for curriculum training.

## Autoresearch

When agents are researching autonomously:

No tags are recorded for human researcher.
Mention clearly source of ideas, novel or prior art.
Record major decisions (OpenAI Staying in the Loop L3 L4 L5)
Minor decisions do not need to be recorded (L1 L2)
Do not change main. However, may use a different branch as virtual control to build off successes.