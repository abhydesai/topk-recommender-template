# Tech stack

The main technology choices for this repo: one line per choice, saying what it is and why
it was chosen, for example the language and framework of the frontend and of the backend,
the database, and where the app is hosted. The dependency files list every package, so
this file lists only the choices a change should not go against. The test, lint and format
tools are in `docs/agents/CHECKS.md`.

Update it in the same change that adds or replaces a choice.

## Choices

- Python 3.12. The typing the code uses is in the standard library.
- The standard library only at run time: `csv`, `argparse`, `json`, `dataclasses` and
  `typing`. There is nothing to install, and every line of the arithmetic can be read.
- No numerical library. The similarity is written with dictionaries and sets. A use with
  larger data replaces the scorer.
- A library with a command line, and no HTTP service. `python -m topk_recommender` runs
  both commands.
- CSV for the input, and JSON for the output of both commands.
- No database and no saved model. The history is read and the scorer is built again on
  every command.
- `uv` to run the commands and the tests. It is the Python tool in
  `docs/agents/CHECKS.md`.
- pytest, `ruff` and `ty` for the checks, as `docs/agents/CHECKS.md` gives for a Python
  backend. This repo has no frontend, so it sets up only that half.
- `npm run check` to run the checks, with `lefthook` for the pre-commit hook, as
  `docs/agents/CHECKS.md` names them. Node.js is needed for the checks only.
- `ai-code-review` to review pull requests, run by
  `.github/workflows/review-pull-requests.yaml`. `docs/agents/REVIEW.md` describes it.
