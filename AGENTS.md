## Experiments

Preregister hypothesis
Follow lab protocol MD
Write MD for findings
Distinguish human vs agent conclusions
Logs cleared periodically

## Code Style

Write minimal code
Code says what it means
Abstract when it makes the code cleaner
Constants should not be CLI flags
Single source of truth
Everything in the right home
Don't repeat yourself
Pass only necessary arguments
Never make unrelated changes
Understand game rules and properties
Backward incompatible by default

## Errors

Fail fast and loud
Leave it to standard errors
Don't check for the impossible

## Avoid

Hashing
Try except
Raise
Wrapped lines

## Comments

Never delete human written comments
Write mostly self documenting code
Explain nonobvious functionality
Use few plain words
Above the exact relevant line
> deprecated but fast

## Naming

Keep variable names concise
Abstract data layout behind names
Good function name obviates docstring

## Tests

Few and broad
Against invariant or reference
Capture assumption not visible in code
Break the code to check the test fails
/tests per module

## Modules

No new top level folders
Level of caution varies by module
Due to blast radius
How is feedback received?
> render, benchmark, playtest

/public - low risk, commit on summary
/ai - medium risk, read every line
/game - high risk, write by hand

## Git

Main repo is public
No commit description
> type(scope): subject
PR description without research
Research in lab/private repo

Unpublished ideas get "proposed by..."
Human approval required to mention in main repo

## Execution

Quick jobs locally
> analysis, testing
Long jobs on Kaggle
> training, evaluation
Prefer CPU to save GPU quota
50 character limit on job title