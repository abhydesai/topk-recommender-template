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

## Status

The build is in progress. The history, the ranking function, the two scorers and the
evaluation are built. The CSV reader and the two commands are not, so there is nothing
to run yet. `docs/SPEC.md` lists what is built, and
`docs/work/build-the-recommender.md` holds the build steps. This README gains the commands and the setup when they exist.

## How it works

![The two commands and the parts they pass through](docs/images/architecture.svg)

Each step is described in `docs/SPEC.md`.

## Swap points

A swap point is a part with one built implementation that someone starting from the
template is likely to replace.

| Swap point | What is built |
|---|---|
| The source | A reader of a CSV file with a user, an item and a timestamp per row |
| The fit function | Similarity between items. Popularity is built as a second one, for the baseline |
| The split | Each user's last item is hidden for the evaluation |

What the template leaves out, such as matrix factorisation and an HTTP service, is
listed with where each would attach in the
["Not built" table of `docs/SPEC.md`](docs/SPEC.md#not-built-and-where-each-attaches).

## Files

| File | What it holds |
|---|---|
| `AGENTS.md` | How to work in this repo |
| `docs/SPEC.md` | How the recommender works, what is built and what is not |
| `docs/spec/recommender.md` | The types, the swap points, the formulas, the errors and the rules |
| `docs/DECISIONS.md` | What was chosen and what was turned down |
| `docs/TECH_STACK.md` | The main technology choices |
| `docs/work/build-the-recommender.md` | The build steps |
| `CHANGELOG.md` | What changed in each version |
| `LICENSE` | The MIT license |
