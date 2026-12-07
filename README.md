# Top-k recommender template

A small top-k recommender to start from. It reads a history of which users chose which
items, and returns for one user the k items they have not chosen and are most likely to
choose next. It also reports how often its lists find an item a user went on to choose,
beside the same count for a list of the most popular items.

It is a template, not a finished product. It builds the least that makes a recommender
work, puts each part that differs between uses behind a swap point, and lists what it
leaves out and where each would attach.

The project knows only users, items and interactions. Nothing in it belongs to one
domain, so it serves a shop, a library, a music service or a game by changing the file
it reads.

## What it does

- **A top-k list for one user.** From a CSV of which users chose which items and when, it
  returns the k items a user has not chosen and is most likely to choose next.
- **Similarity between items.** An item scores high when the users who chose it also
  chose the items this user chose. It has no settings and needs no training.
- **Popularity as the fallback.** A user with little or no history still gets a full
  list, filled in order of popularity.
- **An evaluation.** It hides each user's last item, builds the lists from the rest, and
  reports how often the hidden item is in the list, beside the same rate for a list of
  the most popular items.
- **Two commands**, `recommend` and `evaluate`, with JSON output, and a made-up sample
  file so both run on a fresh clone.

It has no learned model, no saved model and no HTTP service. The full list of what is left
out is in the
["Not built" table of `docs/SPEC.md`](docs/SPEC.md#not-built-and-where-each-attaches).

## How it works

![The two commands and the parts they pass through](docs/images/architecture.svg)

Each step is described in `docs/SPEC.md`.

## Make it your own

1. Create a new repo from this one, under your recommender's own name.
2. Open a coding agent in the repo and say what the recommender is for.

The agent then follows `docs/agents/START.md`. It takes these steps, which you can also
take by hand:

1. It asks about the use: what is recommended and to whom, what counts as an
   interaction, how much data there is, and how the lists are judged.
2. It runs the recommender as it is, on the sample file and then on a file of your own
   interactions.
3. It compares your answers with what is built, and lists which parts your use needs
   replaced or added. You agree the list before any code changes.
4. It makes the repo yours: the name, the README, the spec's overview and the
   changelog.
5. It plans the first piece of work, if there is one.

## Run the two commands

The recommender needs Python 3.12 or later and [uv](https://docs.astral.sh/uv/). Its
code uses the standard library only. On the first run, uv installs the tools the checks
use. Both commands below read the sample file in the repo.

`recommend` takes a file, a user and k, and prints the k best items the user has not
chosen, best first:

```sh
uv run python -m topk_recommender recommend data/sample_interactions.csv user_001 --k 3
```

```json
[
  {
    "item_id": "item_36",
    "score": 2.860630046755379
  },
  {
    "item_id": "item_07",
    "score": 2.8396627383885145
  },
  {
    "item_id": "item_34",
    "score": 2.4726975254034884
  }
]
```

A user who is not in the file gets the most popular items, each with a score of zero.

`evaluate` takes a file and k. It hides each user's last item, builds the lists from the
rest, and counts the users whose hidden item is in their list of k. It prints that count
for the built scorer, called the candidate, beside the count for a list of the most
popular items:

```sh
uv run python -m topk_recommender evaluate data/sample_interactions.csv --k 5
```

```json
{
  "k": 5,
  "users_evaluated": 200,
  "candidate_hits": 117,
  "popularity_hits": 21,
  "candidate_hit_rate": 0.585,
  "popularity_hit_rate": 0.105
}
```

The sample file is made up so that the built scorer does better than popularity, so
these numbers show that the commands work and not how good the method is.

`--k` has no default. Both commands exit with 0. An input error, such as a file that
cannot be opened or a row with a blank user, is printed on standard error with exit
code 1. The message names what is at fault, for example the path of the file or the
line of the row. A wrong command line, such as a missing `--k`, prints the usage and
exits with 2.

Each command reads the file and builds the scorer again. Nothing is saved between
commands.

## Use it from Python

The commands call four functions, which a program can call itself. In a Python session
started in the repo's folder with `uv run python`:

```python
from pathlib import Path

from topk_recommender.interaction_history import build_history
from topk_recommender.item_similarity_scorer import fit_item_similarity
from topk_recommender.read_interactions_csv import read_interactions_csv
from topk_recommender.recommend_top_k import recommend_top_k

history = build_history(read_interactions_csv(Path("data/sample_interactions.csv")))
scorer = fit_item_similarity(history)
for recommendation in recommend_top_k(scorer, history, "user_001", k=3):
    print(recommendation.item_id, recommendation.score)
```

The scorer is built once and serves any number of users. `compare_with_popularity` in
`topk_recommender/compare_with_popularity.py` is the function behind `evaluate`.

## The input file

A CSV file in UTF-8 with a header row and one interaction per row.

| Column | What it holds |
|---|---|
| `user_id` | The user, as any text that is not blank |
| `item_id` | The item, as any text that is not blank |
| `timestamp` | When the user chose the item, as a number. A later choice has a larger number |

Other columns are ignored, and the rows may be in any order. A user and item pair that
repeats counts once, at its earliest time. `data/sample_interactions.csv` starts like
this:

```csv
user_id,item_id,timestamp
user_167,item_18,1700118366
user_200,item_18,1700184330
```

## Swap points

A swap point is a part with one built implementation that someone starting from the
template is likely to replace. There are three. Each is a type in
`topk_recommender/swap_points.py`, and each is named once, in a constant at the top of
`topk_recommender/command_line.py`.

| Swap point | Type | Constant | Built function | File of the built function |
|---|---|---|---|---|
| The source | `ReadInteractions` | `READ_INTERACTIONS` | `read_interactions_csv` | `topk_recommender/read_interactions_csv.py` |
| The fit function | `FitScorer` | `FIT_SCORER` | `fit_item_similarity` | `topk_recommender/item_similarity_scorer.py` |
| The split | `SplitHistory` | `SPLIT_HISTORY` | `hold_out_last_item` | `topk_recommender/compare_with_popularity.py` |

To replace one, write a function of its type in a new module and name it in the
constant. No other module changes.

### The source

A function from a path to interactions. The built one reads the CSV file above. A
reader of a database or of another file format takes its place. It must return every
interaction. The order matters only between interactions with equal timestamps, which
keep the order they are returned in. For a user whose last two choices have equal
timestamps, that order decides which one `evaluate` hides.

### The fit function

A function from a history to a scorer. A scorer is an object whose `score_items` takes a
user and returns a number per item, where a higher number is a better match. The built
one scores an item by its similarity to the items the user has chosen. A new method,
such as matrix factorisation, is a new fit function.

A replacement must hold these:

- The scorer reads nothing but the history its fit function was given.
- `score_items` returns finite numbers. An item it leaves out has a score of zero.
- A user who is not in the history raises no error.

`topk_recommender/popularity_scorer.py` is a second fit function, of 25 lines, to read
as an example.

### The split

A function from a history to a training history and one hidden item per scored user.
It is used by `evaluate` only. The built one hides each user's last item. A replacement
must not leave a user's hidden item in that user's training items, and must not change
the history it was given.

### An example: another fit function

This fit function scores an item by the users who chose it: each of them adds the
number of items they share with the user. Save it as
`topk_recommender/user_overlap_scorer.py`:

```python
"""A fit function: an item scores by what its users share with the user."""

from collections import defaultdict
from collections.abc import Mapping
from dataclasses import dataclass

from topk_recommender.interaction_history import History
from topk_recommender.swap_points import Scorer


@dataclass(frozen=True)
class UserOverlapScorer:
    """A scorer in which each other user adds the items they share with the user."""

    history: History

    def score_items(self, user_id: str) -> Mapping[str, float]:
        """Return a score for each item chosen by a user who shares an item."""
        scores: defaultdict[str, float] = defaultdict(float)
        for chosen in self.history.items_by_user.get(user_id, ()):
            for other_user in self.history.users_by_item[chosen]:
                if other_user != user_id:
                    for item in self.history.items_by_user[other_user]:
                        scores[item] += 1.0
        return dict(scores)


def fit_user_overlap(history: History) -> Scorer:
    """Build the scorer, which keeps the history and computes on each request."""
    return UserOverlapScorer(history)
```

Then, in `topk_recommender/command_line.py`, import it and change one constant:

```python
FIT_SCORER: FitScorer = fit_user_overlap
```

Both commands now use it. `recommend` still leaves out the items the user has chosen,
and `evaluate` still compares it with popularity on the same users.

Two tests in `tests/test_command_line.py` compare a command's output with the built fit
function, `fit_item_similarity`, by name. Name the new function there too, or the test
of `recommend` fails. That test also expects the list `c` then `d`, which another method
may order differently.

### An example: a fit function from a library

A fit function can wrap a library. This one uses
[`implicit`](https://github.com/benfred/implicit), a library under the MIT license for
recommenders that learn from choices alone. Its alternating least squares fits a vector
for each user and for each item, and a user's score for an item is the dot product of
the two vectors. Save it as `topk_recommender/implicit_als_scorer.py`:

```python
"""A fit function from a library: matrix factorisation of choices, by `implicit`."""

from collections.abc import Mapping
from dataclasses import dataclass

import numpy as np
from implicit.als import AlternatingLeastSquares
from scipy.sparse import csr_matrix

from topk_recommender.interaction_history import History
from topk_recommender.swap_points import Scorer


@dataclass(frozen=True)
class FactorScorer:
    """A scorer in which a score is the dot product of a user's and an item's vector."""

    user_vectors: np.ndarray
    item_vectors: np.ndarray
    row_by_user: Mapping[str, int]
    items: tuple[str, ...]

    def score_items(self, user_id: str) -> Mapping[str, float]:
        """Return a score for every item, or none for a user who is not in the history."""
        row = self.row_by_user.get(user_id)
        if row is None:
            return {}
        scores = self.item_vectors @ self.user_vectors[row]
        return dict(zip(self.items, scores.tolist(), strict=True))


def fit_implicit_als(history: History) -> Scorer:
    """Fit a vector per user and per item by alternating least squares."""
    # Sorted ids and a fixed seed give the same vectors whatever the order of the rows.
    row_by_user = {user: row for row, user in enumerate(sorted(history.items_by_user))}
    items = tuple(sorted(history.users_by_item))
    column_by_item = {item: column for column, item in enumerate(items)}
    pairs = [
        (row_by_user[user], column_by_item[item])
        for user, chosen in history.items_by_user.items()
        for item in chosen
    ]
    if not pairs:
        # An empty history has nothing to fit, and no user to give a score to.
        return FactorScorer(np.empty((0, 0)), np.empty((0, 0)), {}, ())
    rows, columns = zip(*pairs, strict=True)
    chosen_matrix = csr_matrix(
        (np.ones(len(pairs), dtype=np.float32), (rows, columns)),
        shape=(len(row_by_user), len(items)),
    )
    model = AlternatingLeastSquares(random_state=0)
    model.fit(chosen_matrix, show_progress=False)
    return FactorScorer(model.user_factors, model.item_factors, row_by_user, items)
```

The template installs no package at run time, so the project that uses this example
adds the library:

```sh
uv add implicit
```

Then import `fit_implicit_als` in `topk_recommender/command_line.py` and name it in
`FIT_SCORER`, as in the example above. To try it without adding the library to the
project, leave out `uv add` and start each command with `uv run --with implicit` in
place of `uv run`.

The model has settings, such as the length of the vectors, and the example leaves each
at the library's default. The run on a public dataset below has its hit count.

### What stays the same for every replacement

These parts are not swap points. A use that needs one of them changed edits the module
itself.

| Part | What it fixes | File |
|---|---|---|
| `build_history` | A user and item pair counts once, at its earliest time. The history keeps each user's items in time order and does not keep the timestamps | `topk_recommender/interaction_history.py` |
| `recommend_top_k` | The candidates are the items in the history that the user has not chosen. They are ordered by score, then by popularity, then by item id, and cut to k | `topk_recommender/recommend_top_k.py` |
| `compare_with_popularity` | The baseline is popularity, the measure is the hit rate at k, and each scored user has one hidden item | `topk_recommender/compare_with_popularity.py` |

### What the template leaves out

The built scorer holds every similarity in dictionaries in memory, and its work grows
with the square of the number of items a user has chosen. The run on MovieLens 100K
below is the largest it has been run on. A larger use replaces the fit function.

Everything else the template leaves out, such as ratings, an item nobody has chosen yet
and an HTTP service, is listed with where each would attach in the
["Not built" table of `docs/SPEC.md`](docs/SPEC.md#not-built-and-where-each-attaches).
`docs/spec/recommender.md` has the types, the formulas, the errors and the rules the
tests check.

## A run on a public dataset

On MovieLens 100K the built scorer finds more hidden items than popularity does, and
matrix factorisation from the `implicit` library finds more than the built scorer. The
library's own similarity between items gives the same lists as the built scorer. The
runs were made by hand on Dec 4 2026.

MovieLens 100K holds ratings of movies, collected by GroupLens at the University of
Minnesota. Each rating was read as one interaction, whatever its value, because the
template has no ratings.

| Scorer | Users scored | Hits at k of 10 | Lowest and highest seed | Hit rate at k of 10 |
|---|---|---|---|---|
| Similarity between items, the built scorer | 943 | 103 | | 0.109 |
| Popularity | 943 | 81 | | 0.086 |
| `implicit` cosine similarity, every similar item kept | 943 | 103 | | 0.109 |
| `implicit` alternating least squares, mean of 5 seeds | 943 | **127.0** | 122 to 134 | **0.135** |
| `implicit` Bayesian personalised ranking, mean of 5 seeds | 943 | 124.0 | 122 to 127 | 0.131 |

<sub>Bold marks the best number in each column.</sub><br>
<sub>A hit is a user whose hidden item, the last one they rated, is in their list of
10.</sub><br>
<sub>The file has 100,000 ratings by 943 users of 1,682 items.</sub><br>
<sub>For 415 of the 943 users, two or more ratings share the latest timestamp. The
hidden item is then the one that comes last in the file, whose order is random.</sub><br>
<sub>The three `implicit` rows are version 0.7.3 at its defaults, except that the cosine
row keeps every similar item, as the built scorer does. Their lists were made by
`recommend_top_k`, as the built scorer's are.</sub><br>
<sub>Alternating least squares and Bayesian personalised ranking each fit a vector per
user and per item from random starting values, so each was run with the seeds 0 to 4.
The example under "Swap points" uses seed 0, which gave the highest count.</sub>

The built scorer has 103 hits among the 943 users, popularity has 81, and alternating
least squares has 127.0 as the mean of five seeds. The library's cosine similarity has
the same 103 hits as the built scorer. It also gave every user the same list of 10, so
the built scorer computes the method as the library does.

| Difference in hits at k of 10 | Difference | Low end of the 95% range | High end of the 95% range |
|---|---|---|---|
| The built scorer minus popularity | 22.0 | 1.0 | 42.0 |
| Alternating least squares minus the built scorer | 24.0 | 5.6 | 42.8 |
| Bayesian personalised ranking minus the built scorer | 21.0 | 2.0 | 39.8 |

<sub>Each range comes from 10,000 resamples of the 943 users, with the same users drawn
for both scorers. A method with seeds counts, for each user, the share of its five seeds
that hit.</sub><br>
<sub>The ranges were worked out outside the template, which has no such test. The "Not
built" table of `docs/SPEC.md` says where one attaches.</sub>

The built scorer is 22.0 hits above popularity, with a range of 1.0 to 42.0, and
alternating least squares is 24.0 above the built scorer, with a range of 5.6 to 42.8.
Each of the three ranges is above zero and each is wide, so the direction of each
difference holds for these users and its size is uncertain. The ranges resample the
users and keep the five fitted seeds, so they do not cover another set of seeds, and
the table has no range between the two factorisations. This is one dataset, with every
rating read as a choice, so it does not show the same differences on other data.

The data is not in this repo, because its licence does not allow redistribution. To
repeat the first two rows, download it into a folder beside the repo, so that no file
of it can be committed, and write the three columns. From the repo's folder:

```sh
mkdir ../movielens-100k
curl -o ../movielens-100k/ml-100k.zip \
  https://files.grouplens.org/datasets/movielens/ml-100k.zip
unzip ../movielens-100k/ml-100k.zip ml-100k/u.data -d ../movielens-100k
awk -F'\t' 'BEGIN { print "user_id,item_id,timestamp" } { print $1 "," $2 "," $4 }' \
  ../movielens-100k/ml-100k/u.data > ../movielens-100k/interactions.csv
uv run python -m topk_recommender evaluate ../movielens-100k/interactions.csv --k 10
```

With `fit_implicit_als` from the example named in `FIT_SCORER`, the same `evaluate`
command gives the count for seed 0 of alternating least squares.

The licence terms are in the dataset's
[README](https://files.grouplens.org/datasets/movielens/ml-100k-README.txt). The dataset
is described in: F. Maxwell Harper and Joseph A. Konstan. 2015. The MovieLens Datasets:
History and Context. ACM Transactions on Interactive Intelligent Systems 5, 4, Article
19. https://doi.org/10.1145/2827872

## At scale

Each command reads the whole file and fits the scorer again, so the first break comes
with the second list asked for, at any size of file: every list pays for the full
build. The breaks that follow, as users, items, interactions and lists grow, are listed
in order with their fix and where it attaches in
["At scale" in `docs/SPEC.md`](docs/SPEC.md#at-scale-what-breaks-first-and-where-the-fix-attaches).

## Change the template

`npm run check` runs the formatter check, the linter, the type checker, the secrets
scan and the tests. It needs Node.js and
[gitleaks](https://github.com/gitleaks/gitleaks) as well as uv. `AGENTS.md` says how to
work in the repo.

## Files

| File | What it holds |
|---|---|
| `topk_recommender/swap_points.py` | The types of the three swap points |
| `topk_recommender/command_line.py` | The two commands, and the three constants that name the built implementations |
| `topk_recommender/interaction_history.py` | `Interaction`, `History` and `build_history` |
| `topk_recommender/read_interactions_csv.py` | The built source |
| `topk_recommender/item_similarity_scorer.py` | The built fit function |
| `topk_recommender/popularity_scorer.py` | The fit function of the baseline |
| `topk_recommender/recommend_top_k.py` | The one ranking function |
| `topk_recommender/compare_with_popularity.py` | The built split, the hit count and the comparison |
| `tests/` | One test file per module, on data made up inside each test |
| `data/sample_interactions.csv` | The made-up sample file |
| `data/make_sample_interactions.py` | The script that writes the sample file, from a fixed seed |
| `AGENTS.md` | How to work in this repo |
| `docs/agents/START.md` | The steps an agent follows once to make the recommender your own |
| `docs/agents/` | The other files `AGENTS.md` points to: the checks, the standards, the review and the mistakes log |
| `docs/SPEC.md` | How the recommender works, what is built and what is not |
| `docs/spec/recommender.md` | The types, the swap points, the formulas, the errors and the rules |
| `docs/DECISIONS.md` | What was chosen and what was turned down |
| `docs/TECH_STACK.md` | The main technology choices |
| `.github/workflows/ci.yaml` | The `check` job, which runs `npm run check` on every push |
| `CHANGELOG.md` | What changed in each version |
| `LICENSE` | The MIT license |
