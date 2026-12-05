# Starting your own recommender from this template

Follow these steps once, in order, in a repo that was started from
`topk-recommender-template`. The last step deletes this file. In the template's own
repo, skip this file.

Change no code until step 3 is agreed. Ask the questions a few at a time and wait for
the answers.

## 1. Ask about the use

- What is recommended, to whom, and where a person sees the list.
- The project's name, as it is written in a title, and whether the repo is public or
  private.
- What counts as an interaction, for example a purchase, a view or a play, where those
  records are kept, and whether each has a time.
- Whether an interaction carries more than the fact of a choice: a rating, a count of
  repeats, or a sign that the user disliked the item.
- About how many users, items and interactions there are.
- Whether an item nobody has chosen yet must be recommended, and what is known about
  such an item.
- Whether some items may not be shown, and whether an item the user already chose may
  be recommended again.
- How the lists are made: one user per command, all users in one run, or a service
  that answers requests.
- How the result is judged: which measure, and against which list in use today.
- How a change reaches `main` and whether `ai-code-review` reviews each change, as
  `docs/agents/REVIEW.md` describes.

## 2. Run the recommender as it is

Follow "Run the two commands" in `README.md` on the sample file. Then ask the person
for a file of their own interactions, or write one from their records, with the three
columns that "The input file" in `README.md` describes. Run `evaluate` on it and
`recommend` for one user the person knows. This shows the person what they start from,
and how the built scorer compares with popularity on their data.

Do not go on until both commands print a result on the sample file. If the person's
records cannot be written as such a file, or a command fails on it, take the reason to
step 3 as one of the answers.

Keep the person's file out of the repo unless they ask for it to be committed.

## 3. Agree what changes

Compare the answers with what is built. `docs/SPEC.md` lists what is built and, under
"Not built, and where each attaches", what is left out. The table below covers the
common cases.

| The answer | What it needs |
|---|---|
| The records can be written as a CSV file of users, items and times, the data is small, and one user per command is enough | Nothing new. Only the file changes |
| The records are in a database, an event stream or another file format | A new function of the type `ReadInteractions` |
| Ratings, counts of repeats or dislikes matter | A field on `Interaction`, a change where `build_history` joins repeats, and a scorer that uses the field |
| An item nobody has chosen must be recommended | A second source for what is known about items, a new fit function that reads it, and a change to the candidates in `recommend_top_k`, which are the items in the history |
| Another method, or a built scorer that does not beat popularity in step 2 | A new function of the type `FitScorer` |
| The data is too large for dictionaries in memory | A new fit function over sparse matrices or approximate search |
| Some items may not be shown | The step in `recommend_top_k` that leaves out chosen items |
| An item the user already chose may be recommended again | The same step in `recommend_top_k`. To score it in `evaluate`, `build_history` must keep repeats, the split must make a repeat a target, and the rule that a hidden item is not in the user's training items must change |
| The result is judged by one cut in time for every user | A new function of the type `SplitHistory`, and timestamps kept on `History`, which holds only each user's order |
| The result is judged by several hidden items per user | A new split, a `HoldOut` that holds several items per user, and a change to `count_hits` |
| Another measure, such as NDCG | A new field on `Comparison`, beside the hit count |
| Lists for all users in one run, or a service | A new entry module beside `command_line.py` that calls `recommend_top_k` |

Show the person the list of what their answers need, in the order you would build it,
and say what stays as it is. Wait for the person to agree to the list. A swap point is
replaced in the constants at the top of `topk_recommender/command_line.py`, and "Swap
points" in `README.md` says what each replacement must hold.

## 4. Make the repo the person's own

- `README.md`: replace the title and the opening with the recommender's own name and
  use. Remove "Make it your own" and the row for `docs/agents/START.md` in "Files".
  Rename "Change the template" to "Change the code". Keep the sections on the commands
  and the input file.
- `AGENTS.md`: replace the "Started from" line with "Started from
  [topk-recommender-template](https://github.com/abhydesai/topk-recommender-template),
  version" followed by the version in the template's `CHANGELOG.md`. Write the answers
  on the way of working under "Before the merge" and "Commits and pushes".
- `.github/workflows/review-pull-requests.yaml`: it runs `ai-code-review` on every pull
  request, and each run is paid. If the person uses that review, ask them to add
  `OPENROUTER_API_KEY` and `ANTHROPIC_API_KEY` to the repo's Actions secrets. If not,
  delete the workflow, the line on `ai-code-review` in `docs/TECH_STACK.md`, and in
  `README.md` the workflow's row in "Files". In both cases, remove from `README.md` the
  paragraph on the inherited workflow under "Change the template".
- `docs/SPEC.md`: rewrite "What the app does" for this recommender. Keep the rest, and
  update it in each change that alters how the recommender works.
- `docs/DECISIONS.md`: keep it. Its entries say why the recommender works as it does.
  Add an entry for each choice made in step 3, with what was turned down.
- `CHANGELOG.md`: replace its entries with one line that names the template version the
  project started from.
- `pyproject.toml`: set `name`, `description` and `version`, then run `uv lock`. Set
  `name` in `package.json` too. The package folder `topk_recommender` keeps its name
  unless the person asks for another.
- `data/`: keep the sample file while the README's commands use it.
- `LICENSE`: it is the template's MIT license. Ask the person which license their
  project has. The MIT license asks that the template's copyright and permission notice
  stay with the code taken from it, so keep that notice in the repo under any choice.

Run `npm run check`.

## 5. Plan the first change and delete this file

If step 3 named anything to build, create the file for the first piece of work in
`docs/work/`, as `docs/work/README.md` describes. Then delete this file and the
"Starting your own recommender" section of `AGENTS.md`.

Ask the person to commit and push. Wait until the `check` job has passed on GitHub.
