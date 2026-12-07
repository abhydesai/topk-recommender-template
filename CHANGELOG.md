# Changelog

What changed in each version of the template, for someone who started from an earlier
one. Add an entry when a change is one a user of the template would notice.

A version is named by its date and is a git tag of the same name. A second version on
the same day adds a number, as in `2026-12-04.1`.

## Unreleased

- An "At scale" section in `docs/SPEC.md`, with a short one in the README: what
  breaks first as the recommender grows, the sign of it, and where each fix attaches.
- A code of conduct, a contributing guide, a security policy, issue forms and a pull
  request template, from agent-repo-template 2026-12-06.1.

## 2026-12-05

- The review workflow, `.github/workflows/review-pull-requests.yaml`, is removed. A
  pull request is reviewed by hand before the merge, as `docs/agents/REVIEW.md`
  describes.

## 2026-12-04.1

- The README has a second example of a fit function, which wraps alternating least
  squares from the `implicit` library.
- The README's run on MovieLens 100K compares the built scorer with three methods of
  `implicit`, and gives a range for each difference in hits.
- The README names the two tests that name the built fit function, which a replacement
  must also be named in.
- `docs/agents/START.md` step 4 refers to the README heading "Change the code" by the
  name an earlier bullet of the step gives it.

## 2026-12-04

The first version. It holds everything `docs/SPEC.md` describes:

- Added `build_history`, which builds a history from interactions.
- Added `recommend_top_k`, which ranks the items a user has not chosen with a scorer
  that the caller supplies.
- Added the two fit functions, `fit_item_similarity` and `fit_popularity`. A user who is
  not in the history gets the most popular items.
- Added `compare_with_popularity`, which hides each user's last item and counts how
  often a scorer's lists and the popularity lists hold it.
- Added the CSV reader, the commands `recommend` and `evaluate`, and a made-up sample
  file, `data/sample_interactions.csv`.
- The CSV reader accepts a file that starts with a byte-order mark, and reports a file
  the `csv` module cannot parse as an input error with the path.
- Added `docs/agents/START.md`, the steps an agent follows once to make the recommender
  someone's own, and the README sections on the commands, the input file and the swap
  points.
- The README records one run on MovieLens 100K, a public dataset that is not in the
  repo.
- The README shows how to call the functions from Python, what each swap point's
  replacement must hold, an example of another fit function, and the parts that are not
  swap points.
