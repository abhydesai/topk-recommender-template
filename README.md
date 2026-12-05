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

`--k` has no default. An input error, such as a file that cannot be opened, is printed
on standard error with exit code 1.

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
template is likely to replace. Each is a type in `topk_recommender/swap_points.py`. To
replace one, write a function of that type and name it in the matching constant at the
top of `topk_recommender/command_line.py`. No other module changes.

| Swap point | Type | Constant | What is built | File of the built function |
|---|---|---|---|---|
| The source | `ReadInteractions` | `READ_INTERACTIONS` | `read_interactions_csv`, a reader of the CSV file above | `topk_recommender/read_interactions_csv.py` |
| The fit function | `FitScorer` | `FIT_SCORER` | `fit_item_similarity`, which scores an item by its similarity to the items the user has chosen | `topk_recommender/item_similarity_scorer.py` |
| The split | `SplitHistory` | `SPLIT_HISTORY` | `hold_out_last_item`, which hides each user's last item for `evaluate` | `topk_recommender/compare_with_popularity.py` |

- The source is a function from a path to interactions. A reader of a database or of
  another file format takes its place.
- The fit function takes a history and returns a scorer, an object whose `score_items`
  gives a number to each item for one user. A new method, such as matrix factorisation,
  is a new fit function. The ranking stays the same for every scorer: chosen items are
  left out, the rest are ordered, and the list is cut to k.
  `topk_recommender/popularity_scorer.py` is a second fit function to read, and the one
  `evaluate` compares against.
- The split takes a history and returns a training history with one hidden item per
  scored user. One cut in time for every user is another split.

`docs/spec/recommender.md` says what a replacement must hold for each. What the template
leaves out, such as ratings and an HTTP service, is listed with where each would attach
in the
["Not built" table of `docs/SPEC.md`](docs/SPEC.md#not-built-and-where-each-attaches).

## Change the template

`npm run check` runs the formatter check, the linter, the type checker, the secrets
scan and the tests. It needs Node.js and
[gitleaks](https://github.com/gitleaks/gitleaks) as well as uv. `AGENTS.md` says how to
work in the repo.

## Files

| File | What it holds |
|---|---|
| `topk_recommender/` | The package: the history, the swap points, the two scorers, the ranking, the evaluation and the commands |
| `data/sample_interactions.csv` | The made-up sample file |
| `data/make_sample_interactions.py` | The script that writes the sample file, from a fixed seed |
| `AGENTS.md` | How to work in this repo |
| `docs/agents/START.md` | The steps an agent follows once to make the recommender your own |
| `docs/SPEC.md` | How the recommender works, what is built and what is not |
| `docs/spec/recommender.md` | The types, the swap points, the formulas, the errors and the rules |
| `docs/DECISIONS.md` | What was chosen and what was turned down |
| `docs/TECH_STACK.md` | The main technology choices |
| `CHANGELOG.md` | What changed in each version |
| `LICENSE` | The MIT license |
