"""The built fit function: items score by their similarity to a user's chosen items."""

from collections import defaultdict
from collections.abc import Mapping
from dataclasses import dataclass
from itertools import combinations
from math import sqrt

from topk_recommender.interaction_history import History
from topk_recommender.swap_points import Scorer


@dataclass(frozen=True)
class ItemSimilarityScorer:
    """A scorer that sums an item's similarities to the items a user has chosen."""

    similarity_by_item: Mapping[str, Mapping[str, float]]
    items_by_user: Mapping[str, tuple[str, ...]]

    def score_items(self, user_id: str) -> Mapping[str, float]:
        """Return a score for each item that shares a user with a chosen item."""
        scores: defaultdict[str, float] = defaultdict(float)
        # Floating-point sums depend on their order. Sorting the chosen items keeps a
        # score the same when rows with equal timestamps come in another order.
        for chosen in sorted(self.items_by_user.get(user_id, ())):
            for other, similarity in self.similarity_by_item.get(chosen, {}).items():
                scores[other] += similarity
        return dict(scores)


def fit_item_similarity(history: History) -> Scorer:
    """Compute the cosine similarity of every two items that share a user."""
    # Walking each user's items visits only the pairs that share a user, so two items
    # with no user in common cost nothing and get no entry.
    shared_users: defaultdict[tuple[str, str], int] = defaultdict(int)
    for items in history.items_by_user.values():
        for pair in combinations(sorted(items), 2):
            shared_users[pair] += 1

    users_by_item = history.users_by_item
    similarity_by_item: defaultdict[str, dict[str, float]] = defaultdict(dict)
    for (item, other), shared in shared_users.items():
        similarity = shared / sqrt(len(users_by_item[item]) * len(users_by_item[other]))
        similarity_by_item[item][other] = similarity
        similarity_by_item[other][item] = similarity
    return ItemSimilarityScorer(dict(similarity_by_item), history.items_by_user)
