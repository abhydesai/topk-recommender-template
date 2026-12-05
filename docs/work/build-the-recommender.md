# Build the recommender

Status: in progress

## What and why

Build the recommender that `docs/SPEC.md` and `docs/spec/recommender.md` describe.
Nothing exists yet beyond the documents.

## Spec

`docs/SPEC.md` and `docs/spec/recommender.md`. The rule numbers below are the ones in
`docs/spec/recommender.md`.

## Plan

Each step ends with `npm run check` passing. Each stage is one pull request, with a
review before its merge.

Stage 1

- [x] 1. Checks, hooks and CI as `docs/agents/CHECKS.md` describes, for the Python half
      only, with the agent hooks for Claude Code. Proof: `npm run check` passes on a
      placeholder module and test, and the `check` job passes on GitHub. Then delete
      `docs/agents/START.md` and "Starting a new project" from `AGENTS.md`.

Stage 2

- [x] 2. `interaction_history.py`: the types and `build_history`. Proof: rules 7 and 8.
- [x] 3. `swap_points.py` and `recommend_top_k.py`, with a scorer written in the tests.
      Proof: rules 1 to 6.

Stage 3

- [x] 4. `popularity_scorer.py`. Proof: rule 8 through a list, rule 4, and the second
      half of rule 10.
- [x] 5. `item_similarity_scorer.py`. Proof: rules 9 and 10.

Stage 4

- [x] 6. `compare_with_popularity.py`: the split, the hit count and the comparison.
      Proof: rules 11 to 16.

Stage 5

- [x] 7. `read_interactions_csv.py`. Proof: rule 17.
- [x] 8. `command_line.py`, `__main__.py` and `data/sample_interactions.csv`. Proof:
      rule 18. By hand, `evaluate` on the sample file shows more hits for the built
      scorer than for popularity, and three users' lists are checked against scores
      worked by hand.

Stage 6

- [x] 9. The README: the two commands, the input file, how to replace each swap point,
      and the files. The architecture diagram is checked against the code. Proof: on a
      fresh clone, the README's commands alone give a list and a comparison.
- [x] 10. One run by hand on a public dataset, after its licence terms are checked. The
      dataset is downloaded and not committed. The README records the comparison, and
      the pull request says what was compared.

## Open questions

None. Step 10 uses MovieLens 100K. Its licence allows research use and forbids
redistribution, so the data is downloaded for the run and stays out of the repo. The
template has its own `docs/agents/START.md`.

## Notes for the next session

Stage 1 is merged: the checks, the hooks, the CI workflow and the pull request
review workflow are on `main`. Stages 2 to 5 are built. Step 9 is done: the README's two commands were run on a
fresh clone, and the architecture diagram was compared with `command_line.py` and needed
no change. Step 10 is done: the README holds the run on MovieLens 100K. What is left is
to close this file and open the pull request of stage 6.
