# Changelog

What changed in each version of the template, for someone who started from an earlier
one. Add an entry when a change is one a user of the template would notice.

A version is named by its date and is a git tag of the same name. A second version on
the same day adds a number, as in `2026-12-04.1`.

## Unreleased

- Added `build_history`, which builds a history from interactions.
- Added `recommend_top_k`, which ranks the items a user has not chosen with a scorer
  that the caller supplies.
- Added the two fit functions, `fit_item_similarity` and `fit_popularity`. A user who is
  not in the history gets the most popular items.
- Added `compare_with_popularity`, which hides each user's last item and counts how
  often a scorer's lists and the popularity lists hold it.
- Added the CSV reader, the commands `recommend` and `evaluate`, and a made-up sample
  file, `data/sample_interactions.csv`.
