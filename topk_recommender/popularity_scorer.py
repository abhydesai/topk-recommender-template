"""The fit function of the baseline: every item scores its number of distinct users."""

from collections.abc import Mapping
from dataclasses import dataclass

from topk_recommender.interaction_history import History
from topk_recommender.swap_points import Scorer


@dataclass(frozen=True)
class PopularityScorer:
    """A scorer that gives every user the same scores: each item's popularity."""

    popularity_by_item: Mapping[str, float]

    def score_items(self, user_id: str) -> Mapping[str, float]:
        """Return each item's popularity, whoever the user is."""
        return self.popularity_by_item


def fit_popularity(history: History) -> Scorer:
    """Build the scorer that scores each item by how many distinct users chose it."""
    return PopularityScorer(
        {item: float(len(users)) for item, users in history.users_by_item.items()}
    )
