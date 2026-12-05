"""Tests of the item similarity scorer (rules 4, 9 and 10)."""

from collections.abc import Mapping

import pytest

from topk_recommender.interaction_history import History, Interaction, build_history
from topk_recommender.item_similarity_scorer import fit_item_similarity
from topk_recommender.recommend_top_k import Recommendation, recommend_top_k


def history_of(items_by_user: Mapping[str, str]) -> History:
    """Build a history in which each user chose the letters of a string, in order."""
    return build_history(
        Interaction(user_id, item_id, float(position))
        for user_id, items in items_by_user.items()
        for position, item_id in enumerate(items)
    )


def test_similarity_equals_the_formula_worked_by_hand_and_is_symmetric() -> None:
    # a has four users, b has nine, and they share two: 2 / sqrt(4 * 9) = 2 / 6.
    only_b = {f"only_b_{number}": "b" for number in range(7)}
    history = history_of(
        {"both_1": "ab", "both_2": "ab", "only_a_1": "a", "only_a_2": "a", **only_b}
    )

    scorer = fit_item_similarity(history)

    assert scorer.score_items("only_a_1")["b"] == pytest.approx(2 / 6)
    assert scorer.score_items("only_b_0")["a"] == pytest.approx(2 / 6)


def test_scores_are_equal_whatever_the_order_of_rows_with_equal_timestamps() -> None:
    # With these users, adding t's three similarities in another order gives a
    # different last digit, so the scores are compared exactly.
    rows = [
        Interaction("ann", "x", 1.0),
        Interaction("ann", "y", 1.0),
        Interaction("ann", "z", 1.0),
        Interaction("bob", "x", 1.0),
        Interaction("bob", "y", 1.0),
        Interaction("bob", "z", 1.0),
        Interaction("bob", "t", 1.0),
        Interaction("cat", "x", 1.0),
        Interaction("dan", "z", 1.0),
    ]
    moved = [rows[2], rows[0], rows[1], *rows[3:]]

    lists = [
        recommend_top_k(fit_item_similarity(history), history, "ann", k=5)
        for history in (build_history(rows), build_history(moved))
    ]

    assert lists[0] == lists[1]


def test_a_score_is_the_sum_of_the_similarities_to_each_chosen_item() -> None:
    # Each item has two users, and each pair of items shares one: every similarity
    # is 1 / sqrt(2 * 2) = 0.5, so c scores 0.5 + 0.5 for ann, who chose a and b.
    history = history_of({"ann": "ab", "bob": "ac", "cat": "bc"})

    scorer = fit_item_similarity(history)

    assert scorer.score_items("ann")["c"] == pytest.approx(1.0)


def test_an_item_that_shares_no_user_with_the_chosen_items_has_no_score() -> None:
    history = history_of({"ann": "a", "bob": "ab", "cat": "c"})

    scorer = fit_item_similarity(history)

    assert scorer.score_items("ann").get("c", 0.0) == 0.0


def test_an_item_chosen_with_the_users_item_ranks_above_a_more_popular_one() -> None:
    # y is chosen with x by bob. z has three users, and none of them chose x.
    history = history_of({"ann": "x", "bob": "xy", "cat": "z", "dan": "z", "eve": "z"})

    recommendations = recommend_top_k(fit_item_similarity(history), history, "ann", k=2)

    assert [each.item_id for each in recommendations] == ["y", "z"]


def test_an_unknown_user_gets_the_popularity_order_with_scores_of_zero() -> None:
    history = history_of({"ann": "ab", "bob": "bc", "cat": "bc"})
    scorer = fit_item_similarity(history)

    assert scorer.score_items("new") == {}
    assert recommend_top_k(scorer, history, "new", k=3) == [
        Recommendation("b", 0.0),
        Recommendation("c", 0.0),
        Recommendation("a", 0.0),
    ]
