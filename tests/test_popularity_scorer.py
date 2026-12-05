"""Tests of the popularity scorer, the baseline (rules 8 and 10)."""

from topk_recommender.interaction_history import Interaction, build_history
from topk_recommender.popularity_scorer import fit_popularity
from topk_recommender.recommend_top_k import Recommendation, recommend_top_k


def test_every_item_scores_its_number_of_distinct_users_for_any_user() -> None:
    history = build_history(
        [
            Interaction("ann", "a", 1.0),
            Interaction("bob", "a", 1.0),
            Interaction("bob", "b", 2.0),
        ]
    )

    scorer = fit_popularity(history)

    assert scorer.score_items("ann") == {"a": 2, "b": 1}
    assert scorer.score_items("not in the history") == {"a": 2, "b": 1}


def test_a_list_ranks_by_distinct_users_and_not_by_rows() -> None:
    history = build_history(
        [
            Interaction("ann", "a", 1.0),
            Interaction("ann", "a", 2.0),
            Interaction("ann", "a", 3.0),
            Interaction("bob", "b", 1.0),
            Interaction("cat", "b", 1.0),
            Interaction("dan", "c", 1.0),
        ]
    )

    recommendations = recommend_top_k(fit_popularity(history), history, "dan", k=2)

    assert recommendations == [Recommendation("b", 2), Recommendation("a", 1)]


def test_a_more_popular_item_ranks_above_one_chosen_with_the_users_item() -> None:
    # y is chosen with x by bob. z has three users, and none of them chose x.
    history = build_history(
        [
            Interaction("ann", "x", 1.0),
            Interaction("bob", "x", 1.0),
            Interaction("bob", "y", 2.0),
            Interaction("cat", "z", 1.0),
            Interaction("dan", "z", 1.0),
            Interaction("eve", "z", 1.0),
        ]
    )

    recommendations = recommend_top_k(fit_popularity(history), history, "ann", k=2)

    assert [each.item_id for each in recommendations] == ["z", "y"]
