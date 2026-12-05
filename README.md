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

On MovieLens 100K the built scorer finds more hidden items than popularity does, by a
smaller margin than on the sample file. The run was made once by hand, on Dec 4 2026.

MovieLens 100K holds ratings of movies, collected by GroupLens at the University of
Minnesota. Each rating was read as one interaction, whatever its value, because the
template has no ratings.

| Scorer | Users scored | Hits at k of 10 | Hit rate at k of 10 |
|---|---|---|---|
| Similarity between items, the built scorer | 943 | **103** | **0.109** |
| Popularity | 943 | 81 | 0.086 |

<sub>Bold marks the better of the two numbers.</sub><br>
<sub>A hit is a user whose hidden item, the last one they rated, is in their list of
10.</sub><br>
<sub>The file has 100,000 ratings by 943 users of 1,682 items.</sub><br>
<sub>For 415 of the 943 users, two or more ratings share the latest timestamp. The
hidden item is then the one that comes last in the file, whose order is random.</sub>

The built scorer has 103 hits among the 943 users and popularity has 81. The template
has no test of whether a difference of this size is chance, so the run shows that the
commands work on data that was not made for them, and not how large the gain is.

The data is not in this repo, because its licence does not allow redistribution. To
repeat the run, download it into a folder beside the repo, so that no file of it can be
committed, and write the three columns. From the repo's folder:

```sh
mkdir ../movielens-100k
curl -o ../movielens-100k/ml-100k.zip \
  https://files.grouplens.org/datasets/movielens/ml-100k.zip
unzip ../movielens-100k/ml-100k.zip ml-100k/u.data -d ../movielens-100k
awk -F'\t' 'BEGIN { print "user_id,item_id,timestamp" } { print $1 "," $2 "," $4 }' \
  ../movielens-100k/ml-100k/u.data > ../movielens-100k/interactions.csv
uv run python -m topk_recommender evaluate ../movielens-100k/interactions.csv --k 10
```

The licence terms are in the dataset's
[README](https://files.grouplens.org/datasets/movielens/ml-100k-README.txt). The dataset
is described in: F. Maxwell Harper and Joseph A. Konstan. 2015. The MovieLens Datasets:
History and Context. ACM Transactions on Interactive Intelligent Systems 5, 4, Article
19. https://doi.org/10.1145/2827872

## Change the template

`npm run check` runs the formatter check, the linter, the type checker, the secrets
scan and the tests. It needs Node.js and
[gitleaks](https://github.com/gitleaks/gitleaks) as well as uv. `AGENTS.md` says how to
work in the repo.

A repo made from this one inherits the review workflow. It needs the Actions secrets
`OPENROUTER_API_KEY` and `ANTHROPIC_API_KEY`, and each run is paid. Delete
`.github/workflows/review-pull-requests.yaml` in a repo that does not use it.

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
| `.github/workflows/review-pull-requests.yaml` | The review of every pull request by `ai-code-review`, which calls paid model APIs |
| `CHANGELOG.md` | What changed in each version |
| `LICENSE` | The MIT license |
