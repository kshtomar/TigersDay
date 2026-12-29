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
From past data, these offer a reliable signal:
(S) should work - 1/2 success, 1/3 nothing, 1/6 failure
(M) might work - 1/3 success, 1/3 nothing, 1/3 failure
(L) long shot - 1/6 success, 1/3 nothing, 1/2 failure

Optionally include hypothesis and Elo prediction.

## Scale

Experiment at 45.2 million simturns at 100 sims per full search.
Automatic scaling rules will handle buffer, curriculum etc.

Noise falls as scale increases.

Additional seeds belong to the same idea and tag.

## Control

The recipe on main, 8 seeds.
Add tested idea to that recipe, 4 seeds.

Usually the control will already have been run.

## Evaluation

Evaluate with 4 opponents at 500 game pairs per match.
Games with 400 simulations, temperature 1 for 6 moves, root noise off.

Use opponents from versioned releases, the models in ai/models/manifest.
Choose opponents near to the anticipated playing strength of the experiment. These are more statistically informative.
Make sure your opponents are unrelated. For example, in distillation or finetuning, the parent is not an appropriate opponent.
Opponents must be the same for control and experiment.

## Promotion

How to know if a method is worth using?

After 4 seeds, compare Elo gain versus control:
above +10 promote
below +0 drop
Otherwise run 4 more seeds, then average all 8 seeds:
above +10 promote
below +10 drop

If promoted, consider as option for versioned release.

## Noise

A run's rating has three independent sources of noise:

- **Seed: SD 6 Elo** from different training RNG seed.
- **Matchup: SD 7 Elo per opponent** from non transitivity against opponents.
- **Evaluation: SD 10 Elo per 500-pair match** from binomial sampling in match games.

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

Mac Mini execution environment is being set up.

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

Separate research repository is being set up.

## Autoresearch

When agents are researching autonomously:

No tags are recorded for human researcher.
Mention clearly source of ideas, novel or prior art.
Record major decisions (OpenAI Staying in the Loop L3 L4 L5)
Minor decisions do not need to be recorded (L1 L2)
Do not change main. However, may use a different branch as virtual control to build off successes.