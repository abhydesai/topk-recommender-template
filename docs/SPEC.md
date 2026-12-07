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

## At scale: what breaks first, and where the fix attaches

Each command runs as one process. It reads the whole file, builds the history and fits
the scorer in that process's memory, and saves nothing when it ends. Each row below is a
break that comes with growth, in the order it comes, and the fix in this design.

| What breaks | What grows | The sign | The fix | Where it attaches |
|---|---|---|---|---|
| Every list rebuilds the history and the scorer | Lists asked for. The file does not need to grow | Each `recommend` takes the time to read the file and fit the scorer, whatever the user and k | A caller that builds the history and the scorer once and calls `recommend_top_k` for each user, or makes the lists for all users in one run. The Python functions already allow it | A new entry module beside `command_line.py` that calls `recommend_top_k`. No swap point changes |
| The built scorer's fit takes too long. It visits every two items of each user | The items each user has chosen. The fit's work grows with the square of that number | Fit time grows faster than the file, and a few users with long histories take most of it. `recommend` and `evaluate` both slow down before the first list | A fit function whose work does not grow with the square of a user's items, such as matrix factorisation, as in the README's example with `implicit` | A new implementation of `FitScorer`, named in `FIT_SCORER` |
| The built scorer runs out of memory. Its dictionaries hold a similarity for every two items that share a user, once in each direction | Items, and the item pairs that share a user | Memory grows during the fit until the process stops | Sparse matrices, or a vector for each user and each item, as in matrix factorisation | A new implementation of `FitScorer`. The "Not built" table puts sparse matrices inside a scorer |
| `evaluate` takes too long. It makes two lists for every scored user, one from the candidate and one from popularity | Users with two or more items, and items | `evaluate` takes many times as long as `recommend` on the same file | A split that hides an item for a sample of users only. The hit rate then rests on fewer users. The selection in the next row also shortens each list | A new implementation of `SplitHistory`, named in `SPLIT_HISTORY`. `count_hits` scores only the users the split returns |
| Each list sorts every item the user has not chosen before the cut to k | Items in the history, and lists asked of a caller that keeps the scorer | Time per list grows with the number of items, whatever k is | Select the k best by the same order (score, then popularity, then item id) without sorting the other candidates. Every candidate is still looked at | `recommend_top_k`, which is not a swap point. The candidates come from the history, so a scorer that scores fewer items does not shorten them |
| Reading and building the history runs out of memory. `read_interactions_csv` returns every row in a list, `build_history` sorts every row before it drops repeats, and `History` holds each pair twice, in `items_by_user` and `users_by_item` | Rows in the file, repeats included | Memory and time grow before the fit starts | Sort and drop repeats in the store the source reads, so `build_history` gets each user and item pair once. When the pairs no longer fit, a `History` that holds them as integer ids or in a store | A new implementation of `ReadInteractions`, named in `READ_INTERACTIONS`, for the source. `build_history` and `History` in `interaction_history.py`, which are not swap points, for the rest |
| Lists miss the choices made since the fit, in a caller that keeps the scorer | New interactions, and the time a full rebuild takes | A user's list still holds items the user chose since the fit, a user new since the fit gets the popularity order, and an item first chosen since the fit is in no list | Rebuild on a schedule. When a rebuild takes longer than the lists may lag, a saved model and updates without a rebuild | Between the fit and the ranking, in `command_line.py` as the "Not built" table says, and in the entry module of the first row |
| Each copy of the caller, one running instance, holds and fits its own history and scorer | Copies, when one cannot serve the lists asked for | Memory across copies is the number of copies times one history and scorer, and a new copy serves no list until its fit ends | Fit once, save the scorer with the history it was built from, and have each copy load both | The saved model of the row above, between the fit and the ranking |

The first row comes with the second list asked for, at any size of file. The rows that
change the code around the swap points are the entry module, the ranking in
`recommend_top_k`, `build_history` and `History`, and the saved model; the fit and the
split are a new implementation of an existing swap point.

## Areas

- Recommender: the types, the swap points, the formulas, the errors and the rules.
  `docs/spec/recommender.md`.
