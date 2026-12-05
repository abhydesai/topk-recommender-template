"""The one ranking function: the k best items a user has not chosen."""

from dataclasses import dataclass

from topk_recommender.interaction_history import History
from topk_recommender.swap_points import Scorer


@dataclass(frozen=True)
class Recommendation:
    """One item of a list, with the score the scorer gave it."""

    item_id: str
    score: float


def recommend_top_k(
    scorer: Scorer, history: History, user_id: str, k: int
) -> list[Recommendation]:
    """Return the k best items the user has not chosen, best first."""
    if k < 1:
        raise ValueError(f"k must be 1 or more, and it is {k}")

    chosen = set(history.items_by_user.get(user_id, ()))
    scores = scorer.score_items(user_id)
    # The candidates come from the history and not from the scorer, so a score for a
    # chosen item or for an item outside the history cannot put that item in the list.
    candidates = [
        Recommendation(item_id, scores.get(item_id, 0.0))
        for item_id in history.users_by_item
        if item_id not in chosen
    ]

    def best_first(candidate: Recommendation) -> tuple[float, int, str]:
        popularity = len(history.users_by_item[candidate.item_id])
        return (-candidate.score, -popularity, candidate.item_id)

    return sorted(candidates, key=best_first)[:k]
