"""Tests of the ranking function, with a scorer written here (rules 1 to 6)."""

from collections.abc import Mapping
from dataclasses import dataclass, field

import pytest

from topk_recommender.interaction_history import History, Interaction, build_history
from topk_recommender.recommend_top_k import Recommendation, recommend_top_k


@dataclass(frozen=True)
class FixedScorer:
    """A scorer that returns the scores it was given, and nothing for other users."""

    scores_by_user: Mapping[str, Mapping[str, float]] = field(default_factory=dict)

    def score_items(self, user_id: str) -> Mapping[str, float]:
        return self.scores_by_user.get(user_id, {})


def history_of(items_by_user: Mapping[str, str]) -> History:
    """Build a history in which each user chose the letters of a string, in order."""
    return build_history(
        Interaction(user_id, item_id, float(position))
        for user_id, items in items_by_user.items()
        for position, item_id in enumerate(items)
    )


def test_a_list_holds_no_item_the_user_has_chosen() -> None:
    history = history_of({"ann": "ab", "bob": "abcd"})
    scorer = FixedScorer({"ann": {"c": 1.0, "d": 2.0}})

    recommendations = recommend_top_k(scorer, history, "ann", k=10)

    assert [each.item_id for each in recommendations] == ["d", "c"]


def test_a_list_has_no_repeats_and_is_as_long_as_k_or_the_candidates() -> None:
    history = history_of({"ann": "a", "bob": "abcd"})
    scorer = FixedScorer({"ann": {"b": 3.0, "c": 2.0, "d": 1.0}})

    two = recommend_top_k(scorer, history, "ann", k=2)
    ten = recommend_top_k(scorer, history, "ann", k=10)

    assert [each.item_id for each in two] == ["b", "c"]
    assert [each.item_id for each in ten] == ["b", "c", "d"]


def test_a_user_who_has_chosen_every_item_gets_an_empty_list() -> None:
    history = history_of({"ann": "a", "bob": "abc"})
    scorer = FixedScorer({"bob": {"a": 1.0}})

    assert recommend_top_k(scorer, history, "bob", k=5) == []


def test_a_list_is_ordered_by_score_then_popularity_then_item_id() -> None:
    # Popularity: b has 1 user, c has 2, d has 2, e has 1. The expected order goes
    # against the order of the item ids at the score and again at the popularity.
    history = history_of({"ann": "a", "bob": "bcd", "cat": "cde"})
    scorer = FixedScorer({"ann": {"b": 1.0, "c": 1.0, "d": 1.0, "e": 9.0}})

    recommendations = recommend_top_k(scorer, history, "ann", k=4)

    assert recommendations == [
        Recommendation("e", 9.0),
        Recommendation("c", 1.0),
        Recommendation("d", 1.0),
        Recommendation("b", 1.0),
    ]


def test_an_item_the_scorer_leaves_out_ranks_as_zero_above_a_negative_score() -> None:
    history = history_of({"ann": "a", "bob": "bcd"})
    scorer = FixedScorer({"ann": {"b": -1.0, "d": 1.0}})

    recommendations = recommend_top_k(scorer, history, "ann", k=3)

    assert recommendations == [
        Recommendation("d", 1.0),
        Recommendation("c", 0.0),
        Recommendation("b", -1.0),
    ]


def test_k_of_one_returns_only_the_best_item() -> None:
    history = history_of({"ann": "a", "bob": "bcd"})
    scorer = FixedScorer({"ann": {"c": 2.0, "d": 1.0}})

    assert recommend_top_k(scorer, history, "ann", k=1) == [Recommendation("c", 2.0)]


def test_equal_input_gives_an_equal_list_whatever_the_order_of_the_rows() -> None:
    interactions = [
        Interaction("ann", "a", 1.0),
        Interaction("bob", "d", 1.0),
        Interaction("bob", "c", 2.0),
        Interaction("cat", "b", 1.0),
        Interaction("cat", "c", 2.0),
    ]
    scorer = FixedScorer({"ann": {"b": 1.0, "d": 1.0}})

    in_order = recommend_top_k(scorer, build_history(interactions), "ann", k=3)
    reversed_rows = recommend_top_k(
        scorer, build_history(reversed(interactions)), "ann", k=3
    )

    assert [each.item_id for each in in_order] == ["b", "d", "c"]
    assert reversed_rows == in_order


def test_an_unknown_user_gets_the_popularity_order_with_scores_of_zero() -> None:
    history = history_of({"ann": "ab", "bob": "bc", "cat": "bc"})
    scorer = FixedScorer({"ann": {"c": 5.0}})

    recommendations = recommend_top_k(scorer, history, "nobody", k=3)

    assert recommendations == [
        Recommendation("b", 0.0),
        Recommendation("c", 0.0),
        Recommendation("a", 0.0),
    ]


def test_a_high_score_for_a_chosen_or_an_unknown_item_does_not_list_it() -> None:
    history = history_of({"ann": "a", "bob": "ab"})
    scorer = FixedScorer({"ann": {"a": 100.0, "not in the history": 100.0, "b": 1.0}})

    recommendations = recommend_top_k(scorer, history, "ann", k=5)

    assert recommendations == [Recommendation("b", 1.0)]


@pytest.mark.parametrize("k", [0, -1])
def test_k_below_one_raises_a_value_error_that_names_the_value(k: int) -> None:
    history = history_of({"ann": "a", "bob": "ab"})

    with pytest.raises(ValueError, match=rf"(?<![\d-]){k}(?!\d)"):
        recommend_top_k(FixedScorer(), history, "ann", k=k)
