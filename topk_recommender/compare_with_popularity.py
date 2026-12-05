"""The evaluation: how often a scorer's lists hold a hidden item, beside popularity."""

from collections import defaultdict
from collections.abc import Mapping
from dataclasses import dataclass

from topk_recommender.interaction_history import History
from topk_recommender.popularity_scorer import fit_popularity
from topk_recommender.recommend_top_k import recommend_top_k
from topk_recommender.swap_points import FitScorer, HoldOut, Scorer, SplitHistory


@dataclass(frozen=True)
class Comparison:
    """The hits of a candidate scorer and of popularity, over the same users."""

    k: int
    users_evaluated: int
    candidate_hits: int
    popularity_hits: int
    candidate_hit_rate: float
    popularity_hit_rate: float


def hold_out_last_item(history: History) -> HoldOut:
    """Hide the last item of each user who has two or more items."""
    held_out_item_by_user = {
        user: items[-1] for user, items in history.items_by_user.items() if len(items) > 1
    }
    train_items_by_user = {
        user: items[:-1] if user in held_out_item_by_user else items
        for user, items in history.items_by_user.items()
    }
    return HoldOut(_history_of(train_items_by_user), held_out_item_by_user)


def _history_of(items_by_user: Mapping[str, tuple[str, ...]]) -> History:
    """Build a history from each user's items, which are already in time order."""
    # An item is known only if a user still holds it, so an item hidden from its
    # only user is not a key and cannot be a candidate.
    users_by_item: defaultdict[str, set[str]] = defaultdict(set)
    for user, items in items_by_user.items():
        for item in items:
            users_by_item[item].add(user)
    return History(
        items_by_user=items_by_user,
        users_by_item={item: frozenset(users) for item, users in users_by_item.items()},
    )


def count_hits(scorer: Scorer, hold_out: HoldOut, k: int) -> int:
    """Count the users whose hidden item is in their list of k."""
    return sum(
        any(
            recommendation.item_id == hidden_item
            for recommendation in recommend_top_k(scorer, hold_out.train, user, k)
        )
        for user, hidden_item in hold_out.held_out_item_by_user.items()
    )


def compare_with_popularity(
    history: History,
    fit_candidate: FitScorer,
    k: int,
    split: SplitHistory = hold_out_last_item,
) -> Comparison:
    """Count the hits of a candidate scorer and of popularity on the same hidden items."""
    if k < 1:
        raise ValueError(f"k must be 1 or more, and it is {k}")
    hold_out = split(history)
    users_evaluated = len(hold_out.held_out_item_by_user)
    if users_evaluated == 0:
        raise ValueError("the split hid no item, so no user can be scored")

    # Both scorers are fitted on the training history only, so neither has seen a
    # user's choice of the item hidden from that user.
    candidate_hits = count_hits(fit_candidate(hold_out.train), hold_out, k)
    popularity_hits = count_hits(fit_popularity(hold_out.train), hold_out, k)
    return Comparison(
        k=k,
        users_evaluated=users_evaluated,
        candidate_hits=candidate_hits,
        popularity_hits=popularity_hits,
        candidate_hit_rate=candidate_hits / users_evaluated,
        popularity_hit_rate=popularity_hits / users_evaluated,
    )
