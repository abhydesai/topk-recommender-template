# The recommender in detail

What `docs/SPEC.md` leaves out: the input file, the types, the swap points, the
functions, how each step decides, the errors and the rules.

## The input file

A CSV file in UTF-8 with a header row. A byte-order mark at the start of the file is
accepted.

| Column | Rule |
|---|---|
| `user_id` | A string, used as written. Not blank |
| `item_id` | A string, used as written. Not blank |
| `timestamp` | A finite number. A later choice has a larger number |
| Any other column | Ignored |

The rows may be in any order. Two rows with equal timestamps keep the order they have in
the file.

## Modules

The package is `topk_recommender/`, on the standard library only.

| Module | What it holds |
|---|---|
| `interaction_history.py` | `Interaction`, `History` and `build_history` |
| `swap_points.py` | The types of the three swap points, and `HoldOut` |
| `read_interactions_csv.py` | The built source |
| `recommend_top_k.py` | `Recommendation` and the one ranking function |
| `item_similarity_scorer.py` | The built fit function |
| `popularity_scorer.py` | The fit function of the baseline |
| `compare_with_popularity.py` | The built split, the hit count and the comparison |
| `command_line.py`, `__main__.py` | The two commands, and the one place that names the source, the fit function and the split |

## Types

```python
@dataclass(frozen=True)
class Interaction:
    user_id: str
    item_id: str
    timestamp: float


@dataclass(frozen=True)
class History:
    items_by_user: Mapping[str, tuple[str, ...]]  # distinct items, oldest first
    users_by_item: Mapping[str, frozenset[str]]  # its keys are every known item


@dataclass(frozen=True)
class Recommendation:
    item_id: str
    score: float


@dataclass(frozen=True)
class HoldOut:
    train: History
    held_out_item_by_user: Mapping[str, str]


@dataclass(frozen=True)
class Comparison:
    k: int
    users_evaluated: int
    candidate_hits: int
    popularity_hits: int
    candidate_hit_rate: float
    popularity_hit_rate: float
```

## Swap points

```python
class Scorer(Protocol):
    def score_items(self, user_id: str) -> Mapping[str, float]: ...


ReadInteractions = Callable[[Path], Iterable[Interaction]]
FitScorer = Callable[[History], Scorer]
SplitHistory = Callable[[History], HoldOut]
```

| Swap point | What is built | What a replacement must hold |
|---|---|---|
| `ReadInteractions` | `read_interactions_csv` | It returns every interaction. The order matters only between interactions with equal timestamps, which keep it |
| `FitScorer` | `fit_item_similarity`, and `fit_popularity` for the baseline | The scorer it returns reads nothing but the history it was given. `score_items` returns a finite number for any items, an item it leaves out has a score of zero, and an unknown user raises no error. What it returns for an unknown user is its own choice |
| `SplitHistory` | `hold_out_last_item` | No user's hidden item is in that user's training items, and the history it was given is not changed |

A replacement is named in `command_line.py`. No other module changes.

## Functions

```python
def build_history(interactions: Iterable[Interaction]) -> History: ...


def read_interactions_csv(csv_path: Path) -> list[Interaction]: ...


def fit_item_similarity(history: History) -> Scorer: ...


def fit_popularity(history: History) -> Scorer: ...


def recommend_top_k(
    scorer: Scorer, history: History, user_id: str, k: int
) -> list[Recommendation]: ...


def hold_out_last_item(history: History) -> HoldOut: ...


def count_hits(scorer: Scorer, hold_out: HoldOut, k: int) -> int: ...


def compare_with_popularity(
    history: History,
    fit_candidate: FitScorer,
    k: int,
    split: SplitHistory = hold_out_last_item,
) -> Comparison: ...


def main(argv: Sequence[str] | None = None) -> int: ...
```

`recommend_top_k` is given the history its scorer was built from.

## How each step decides

- History. `build_history` sorts the interactions by timestamp, keeping the file order
  of equal ones. A user and item pair that repeats is kept once, at its first place.
- Popularity. An item's popularity is the number of distinct users who chose it.
  `fit_popularity` returns a scorer that gives every item its popularity, for any user.
- Similarity. For items a and b, with `U(a)` the set of users who chose a, the
  similarity is `|U(a) ∩ U(b)| / sqrt(|U(a)| * |U(b)|)`. `fit_item_similarity` computes
  it once, for every two items that share a user, by walking each user's items.
- Score. The built scorer's score for a user and an item is the sum of the item's
  similarities to each item the user has chosen.
- New user. A user who is not in the history has chosen nothing, so every item is a
  candidate. This is the cold-start case. The similarity scorer returns an empty
  mapping for such a user, so every score is zero and the list is the popularity
  order. The popularity scorer returns the same scores as for any other user.
- Candidates. The candidates for a user are the items in the history that the user has
  not chosen. A score the scorer returns for any other item is ignored.
- Order. Candidates are ordered by score from high to low, then by popularity from high
  to low, then by item id in ascending string order. The list is the first k.
- Split. `hold_out_last_item` hides the last item of each user who has two or more
  items. A user with one item stays whole in the training history and is not scored.
- Hit. A user is a hit when the hidden item is in the user's list of k, made from the
  training history. A hidden item that no one chose in the training history is not a
  candidate, so it is a miss for both scorers.
- Hit rate. Each hit rate is the hits divided by the users scored.

## The commands

```sh
uv run python -m topk_recommender recommend <csv> <user_id> --k <k>
uv run python -m topk_recommender evaluate <csv> --k <k>
```

`--k` has no default and must be given.

`recommend` prints a JSON array of objects with `item_id` and `score`, best first.
`evaluate` prints a JSON object with the fields of `Comparison`. Both exit with 0.

A wrong command line, such as a missing `--k` or a k that is not a whole number, is
refused by the argument parser before `main` reads the file. It prints the usage on
standard error and exits with 2.

## Errors

Every input error is a `ValueError`. `main` prints its message on standard error, prints
no result, and returns 1.

| Input | Message names |
|---|---|
| A file that cannot be opened | The path |
| A file the `csv` module cannot parse | The path |
| A header without `user_id`, `item_id` or `timestamp` | The missing column |
| A blank `user_id` or `item_id` | The line |
| A timestamp that is not a finite number | The line |
| k below 1 | The value |
| An evaluation in which no user has two items | That no user can be scored |

## The sample file

`data/sample_interactions.csv` is made up, so that both commands run on a fresh clone
and the comparison has a known direction. Ids have the forms `user_001` and `item_01`.

| Property | Value |
|---|---|
| Users | 200 |
| Items | 60 |
| Rows | 1,780 |
| Hidden groups of items | 5, of 12 items each |
| Choices per user | 6 to 12 distinct items |
| Chance that one draw of a choice is from the user's own group | 0.8 |

`data/make_sample_interactions.py` writes the file, from a fixed seed, so a run of it
gives the same file again. Each user belongs to one group. A choice drawn from the own
group favours some of its items, so that a few items are popular, and every other choice
is drawn from all 60 items.

## Rules

Each rule is checked by a test on data made up inside the test.

1. A list holds no item the user has chosen.
2. A list has no repeats, and its length is the smaller of k and the number of
   candidates. A user who has chosen every item gets an empty list.
3. A list is ordered by score, then popularity, then item id, so equal input gives an
   equal list whatever the order of the rows.
4. An unknown user gets the popularity order, each item with a score of zero from the
   built scorer, and no error.
5. A scorer that gives a high score to an item the user has chosen, or to an item not in
   the history, does not put that item in the list.
6. k below 1 raises `ValueError` in `recommend_top_k` and in `compare_with_popularity`.
7. `build_history` counts a repeated pair once, at its earliest time, and keeps each
   user's items in time order. Rows with equal timestamps keep their file order.
8. Popularity counts distinct users, not rows.
9. Similarity is symmetric and equals the formula on a case worked by hand.
10. For a user who chose item x, an item chosen by x's other users ranks above a more
    popular item that shares no user with x. The popularity scorer ranks the same two
    items the other way.
11. `hold_out_last_item` hides the last item of each user with two or more items. That
    item is not in the user's training items, a user with one item is whole in the
    training history and is not scored, the training history plus the hidden items give
    back the input, and the input is unchanged.
12. `compare_with_popularity` passes only the training history to both fit functions.
    The test uses a fit function that records what it was given.
13. The hits and the hit rates equal values worked by hand, and a hidden item that is
    absent from the training history is a miss.
14. Both hit counts are over the same users at the same k. With `fit_popularity` as the
    candidate, the two counts are equal.
15. An evaluation in which no user has two items raises `ValueError`.
16. A scorer and a split written inside a test work through `recommend_top_k` and
    `compare_with_popularity` with no other module changed.
17. The CSV reader ignores other columns, and raises `ValueError` for each row of the
    errors table that concerns the file.
18. `main` on a file written to a temporary folder returns 0 and prints the list
    `recommend_top_k` returns. A missing file returns 1.

That no name or value in the project belongs to one domain is checked in review, not by
a test.
