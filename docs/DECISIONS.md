# Decisions

A dated log of decisions about this repo: what was chosen, and what was turned down or not
built.

## Keeping this log

- Add an entry when the user decides for or against something that someone might later
  question or redo, for example a feature that was considered and not built. Leave out
  routine implementation detail.
- Add new entries at the end. Don't edit old entries. To reverse a decision, add a new
  entry that names the one it replaces.
- Before proposing a new approach or feature, search this file for an earlier decision on
  it.
- When this file gets long, move the older entries to `docs/decisions/` and link to them
  from here.

## Entry format

```markdown
### YYYY-MM-DD: the decision in one sentence

- Why: the reason, in a sentence or two.
- Rejected or not built: what was turned down, and why.
```

## Log

### 2026-12-04: the project knows only users, items and interactions, and nothing of one domain

- Why: the same project is meant to serve any use by changing the data it reads.
- Rejected or not built: names, types, rules or sample data taken from one use, such as
  a game's players and characters.

### 2026-12-04: the built method is similarity between items

- Why: the similarities are computed once per build and reused for every user, there is
  no training loop, and a list can be checked by hand.
- Rejected or not built: overlap between users, which walks the other users on every
  request; matrix factorisation and learned models, which attach as another fit
  function.

### 2026-12-04: the swap point for the method is a scorer, returned already built by a fit function

- Why: one ranking function leaves out chosen items, orders and cuts to k for every
  scorer, so a new method cannot break those rules. A fit function leaves no state in
  which a model exists and is not built.
- Rejected or not built: a swap point for the whole model, which returns the finished
  list; a class with `fit` and then `recommend`.

### 2026-12-04: time is a timestamp column, given as a number

- Why: a file that is out of order still gives a correct evaluation, and a number needs
  no parsing rules.
- Rejected or not built: row order as time, which holds out the wrong item with no sign
  when a file is not sorted; a date and time with a time zone.

### 2026-12-04: the evaluation hides each user's last item, and the split can be replaced

- Why: every user with two or more items is scored, so a small file still gives a usable
  count.
- Rejected or not built: one cut in time for every user. It is the stricter measure,
  because with each user's last item the training history holds other users' later
  choices. It scores fewer users, and it attaches as another split function.

### 2026-12-04: the repo holds a made-up sample file, and the last build step runs once by hand on a public dataset

- Why: both commands run on a fresh clone, and the method is also shown on data that was
  not made to suit it.
- Rejected or not built: the made-up file alone; a public dataset alone, which needs a
  download before anything runs.

### 2026-12-04: a list holds item ids with their scores, and an item filled in by popularity has a score of zero

- Why: a person can check a list by hand against the formula, and the ranking function
  already has every score.
- Rejected or not built: item ids alone; a separate case for items with no score.

### 2026-12-04: the metric is hit rate at k, reported with the hit counts

- Why: with one hidden item per user it is the plain count of users whose item was
  found, and it is the same for both scorers.
- Rejected or not built: NDCG at k, which also rewards a hit near the top of the list.
  It attaches beside the hit count.

### 2026-12-04: in the evaluation a scorer can return only items in the training history

- Why: a live system cannot return an item it has no record of. A hidden item seen
  nowhere else is a miss.
- Rejected or not built: letting a scorer return every item in the file, hidden ones
  included.

### 2026-12-04: the built scorer has no settings

- Why: each setting is a value someone must tune, and the template builds the least
  that works.
- Rejected or not built: a limit on the similar items kept per item, and a switch for
  the popularity fill.

### 2026-12-04: the commands print JSON, and k below 1 is an error

- Why: another program can read JSON, and a request for no items is a mistake by the
  caller.
- Rejected or not built: one id per line; an empty list for k of zero.

### 2026-12-04: the checks run through `npm run check`

- Why: it is the command `docs/agents/CHECKS.md` names, and `llm-gateway-template` runs
  its checks the same way.
- Rejected or not built: a Makefile or bare `uv run` commands.

### 2026-12-04: a scorer must not raise for an unknown user, and what it returns is its own choice

- Why: the popularity scorer does not look at the user, so it returns every item's
  popularity for anyone, and a replacement that ignores the user is likely. A new user
  still gets the most popular items from the similarity scorer, because it returns no
  scores for them and ties in score are ordered by popularity.
- Rejected or not built: every scorer returns an empty mapping for an unknown user. The
  popularity scorer would have to keep the set of known users only to make that check.

### 2026-12-04: the run on a public dataset uses MovieLens 100K, and its data stays out of the repo

- Why: it is small and widely used for this kind of scorer, and its licence allows
  research use. The licence does not allow redistribution, so the README holds the
  numbers and the steps to repeat the run.
- Rejected or not built: committing the data or a converted copy of it; a conversion
  script in the repo.

### 2026-12-04: the template has `docs/agents/START.md`

- Why: it tells the agent of someone who starts from the template how to begin: what to
  ask, what to run, and what to change.
- Rejected or not built: the README's section on swap points as the only guidance.

### 2026-12-04: a method from a library is an example in the README, and is not added as code

- Why: the template installs nothing at run time and every line of its arithmetic can be
  read. The example shows that such a method attaches as a fit function.
- Rejected or not built: `implicit` as an optional dependency, with a module for its fit
  function and a test that is skipped when the library is absent.

### 2026-12-05: the review runs by hand, not from a workflow on each pull request

- Why: a repo made from the template inherits the workflow, and without the two model
  keys in its Actions secrets the review fails on the first pull request. The review
  by hand in `docs/agents/REVIEW.md` is the one path.
- Rejected or not built: keeping the workflow; a guard that skips the review when the
  keys are missing.

### 2026-12-06: Add the community files from agent-repo-template 2026-12-06.1

- Why: the repo is public, and GitHub's Community standards checklist looks for a code of
  conduct, a contributing guide, a security policy, issue templates and a pull request
  template. All five were added; security reports go through GitHub's private
  vulnerability reporting.
- Rejected or not built: an email or forwarding address for reports, since the maintainer
  is one person; the Contributor Covenant, whose promise to investigate every report one
  person cannot keep.
