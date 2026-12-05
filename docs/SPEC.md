# Spec

How the whole app works. Update it in the same change that alters how the app works.

## Keeping this file short

This file stays an overview that can be read in one sitting. When a section grows past
about a page, move its detail to `docs/spec/<area>.md` and leave here a short summary with
a link to that file. A reader starts here and opens only the area files the task needs.

## What each section holds

- "What the app does": what the app is, who it is for and what it does for them.
- "How it works": the main parts of the app and how they connect, with an architecture
  diagram of the app whose file is in `docs/images/`.
- "Areas": one entry per area, with a short summary and a link to its file in
  `docs/spec/` if it has one.

## What the app does

`topk-recommender-template` is a small Python library with a command line. It reads a
history of which users chose which items, and returns for one user the k items they have
not chosen and are most likely to choose next. It also measures itself: it hides part of
the history, builds its lists from the rest, and reports how often a hidden item is in a
user's list, beside the same count for a list of the most popular items.

The project knows only users, items and interactions. An interaction is one record that
a user chose an item at a time. Nothing in the code, the names or the sample data
belongs to one domain, so the same project serves a shop, a library, a music service or
a game by changing the file it reads.

The project is a template. Someone starts from it and changes it for their own use, so it
builds little, puts each part that differs between uses behind a swap point, and lists
what it leaves out and where each would attach. A swap point is a part with one built
implementation that someone starting from the template is likely to replace.

## What is built

Update this section in the change that builds a part.

| Part | State |
|---|---|
| The history: `Interaction`, `History` and `build_history` | Built |
| The types of the three swap points | Built |
| The ranking function `recommend_top_k` | Built |
| The two fit functions: item similarity and popularity | Built |
| The split, the hit count and the comparison | Built |
| The CSV reader | Built |
| The two commands and the sample file | Built |

## How it works

![The two commands and the parts they pass through](images/architecture.svg)

Three terms are used below. The history is every user's chosen items, each counted once,
in the order the user first chose them. A scorer gives a number to each item for one
user, where a higher number means a better match. A fit function takes a history and
returns a scorer built from it.

The command `recommend` takes a file, a user and k, and follows this path:

1. Source. The interactions are read from a CSV file with the columns `user_id`,
   `item_id` and `timestamp`.
2. History. The interactions are sorted by time and turned into a history. A user and
   item pair that repeats counts once, at its earliest time.
3. Fit. The fit function builds a scorer from the history. The built one computes a
   similarity between every two items that share a user.
4. Rank. One fixed function asks the scorer for the user's scores, leaves out the items
   the user has chosen, orders the rest and cuts the list to k. It is the same function
   for every scorer.
5. The list is printed as JSON, each item with its score.

The command `evaluate` takes a file and k, and follows this path:

1. Source and history, as above.
2. Split. Each user's last item is hidden. The rest is the training history. A user
   with one item is not scored.
3. Fit. The scorer under test, called the candidate, and the popularity scorer are
   each built from the training history only.
4. Rank. Both lists are made for every scored user by the same fixed function.
5. Count. A hit is a user whose hidden item is in the list. The comparison is printed as
   JSON: the users scored, and the hits and hit rate at k for each of the two.

The built scorer uses similarity between items. Two items are similar when the same
users chose both. A user's score for an item is the sum of that item's similarities to
the items the user has chosen. An item that shares no user with them has a score of
zero, and items with equal scores are ordered by popularity, so a user with no history
gets the most popular items.

The types, the swap points, the formulas, the errors and the rules are in
`docs/spec/recommender.md`.

## Features

| Feature | Kind |
|---|---|
| A CSV source with a user, an item and a timestamp per row | Core |
| A history in which each user and item pair counts once | Core |
| A scorer from similarity between items, with no settings | Core |
| A popularity scorer, used as the baseline of the evaluation | Core |
| One ranking function for every scorer: chosen items left out, a fixed order, the cut to k | Core |
| An evaluation that hides each user's last item and reports hit rate at k against popularity | Core |
| The commands `recommend` and `evaluate`, with JSON output | Core |
| Three swap points: the source, the fit function and the split | Core |
| A made-up sample file, so both commands run on a fresh clone | Extra |
| A full list for a user with little or no history, filled in popularity order | Extra |
| Input errors that name the line or the value at fault | Extra |

## Not built, and where each attaches

| Feature | Where it attaches |
|---|---|
| Other sources: a database, an event stream, another file format | A new source function that returns interactions, named in `command_line.py` |
| Other models: matrix factorisation, similarity between users, a learned model | A new fit function that returns a scorer, named in `command_line.py` |
| One cut in time for every user, in place of each user's last item | A new split function, passed to `compare_with_popularity`, and the timestamps, which `History` would need to keep |
| Several hidden items per user, or repeated splits | A new split function, `HoldOut`, which holds one item per user, and the hit count in `compare_with_popularity` |
| More metrics, such as NDCG and coverage | Beside the hit count in `compare_with_popularity`, as new fields on `Comparison` |
| A test of whether the difference between the two hit rates is chance | In `compare_with_popularity`, which holds both hit counts on the same users |
| Ratings, counts of repeats, weights and negative feedback | A field on `Interaction`, `build_history` where repeats are joined, and the scorers |
| More weight for recent choices | Inside a scorer, using the timestamps, which `History` would need to keep |
| Attributes of users or items, for an item nobody has chosen yet | A second source, a new fit function that reads it, and the candidates in `recommend_top_k`, which are the items in the history |
| Rules on which items may be shown, such as availability | The step in `recommend_top_k` that leaves out chosen items |
| Reordering for variety or business weights | In `recommend_top_k`, after the order and before the cut to k |
| Recommending an item the user already chose | The same step in `recommend_top_k`, `build_history`, which keeps a repeated pair once, and the split, where a repeat becomes a target and the rule that a hidden item is not in the user's training items no longer holds |
| Settings on the model, such as a limit on similar items kept, and their tuning | Parameters of a fit function, and a loop around `compare_with_popularity` |
| A saved model, and updates without a rebuild | Between the fit and the ranking in `command_line.py` |
| An HTTP service, and lists for all users in one run | A new entry module beside `command_line.py` that calls `recommend_top_k` |
| Large data: sparse matrices and approximate search | Inside a scorer |
| An explanation with each item | The built scorer, which holds the similarities, and a field on `Recommendation` |
| A live experiment, and a log of the lists shown | The caller of `recommend_top_k` |

## Areas

- Recommender: the types, the swap points, the formulas, the errors and the rules.
  `docs/spec/recommender.md`.
