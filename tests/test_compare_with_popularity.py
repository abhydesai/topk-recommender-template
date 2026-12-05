"""Tests of the split, the hit count and the comparison (rules 6 and 11 to 16)."""

from collections.abc import Mapping
from dataclasses import dataclass

import pytest

from topk_recommender import compare_with_popularity as comparison_module
from topk_recommender.compare_with_popularity import (
    Comparison,
    compare_with_popularity,
    count_hits,
    hold_out_last_item,
)
from topk_recommender.interaction_history import History, Interaction, build_history
from topk_recommender.item_similarity_scorer import fit_item_similarity
from topk_recommender.popularity_scorer import fit_popularity
from topk_recommender.swap_points import HoldOut, Scorer


def history_of(items_by_user: Mapping[str, str]) -> History:
    """Build a history in which each user chose the letters of a string, in order."""
    return build_history(
        Interaction(user_id, item_id, float(position))
        for user_id, items in items_by_user.items()
        for position, item_id in enumerate(items)
    )


# The history the hit counts below are worked from. hold_out_last_item leaves
#   pat: a b (c hidden)   quin: a c (b hidden)   rae: a (z hidden)   sam: a (n hidden)
#   tom, uma, val: z
# so in the training history a has 4 users, z has 3, b and c have 1, and n has none.
# With k of 1, popularity lists z for everyone scored: a hit for rae only. Similarity
# lists c for pat and b for quin (hits), and b for rae and sam (misses). n is in no
# list, because no one chose it in the training history.
WORKED_HISTORY = {
    "pat": "abc",
    "quin": "acb",
    "rae": "az",
    "sam": "an",
    "tom": "z",
    "uma": "z",
    "val": "z",
}


def test_the_split_hides_the_last_item_of_each_user_with_two_or_more_items() -> None:
    history = history_of({"ann": "abc", "bob": "ba", "cat": "c"})

    hold_out = hold_out_last_item(history)

    assert hold_out.held_out_item_by_user == {"ann": "c", "bob": "a"}
    assert hold_out.train.items_by_user == {
        "ann": ("a", "b"),
        "bob": ("b",),
        "cat": ("c",),
    }
    assert hold_out.train.users_by_item == {
        "a": frozenset({"ann"}),
        "b": frozenset({"ann", "bob"}),
        "c": frozenset({"cat"}),
    }


def test_the_training_history_plus_the_hidden_items_give_back_the_input() -> None:
    history = history_of(WORKED_HISTORY)
    unchanged = history_of(WORKED_HISTORY)

    hold_out = hold_out_last_item(history)

    put_back = {
        user: items
        + tuple(
            [hold_out.held_out_item_by_user[user]]
            if user in hold_out.held_out_item_by_user
            else []
        )
        for user, items in hold_out.train.items_by_user.items()
    }
    assert put_back == history.items_by_user
    assert history == unchanged


def test_the_hits_and_the_hit_rates_equal_the_values_worked_by_hand() -> None:
    comparison = compare_with_popularity(
        history_of(WORKED_HISTORY), fit_item_similarity, k=1
    )

    assert comparison == Comparison(
        k=1,
        users_evaluated=4,
        candidate_hits=2,
        popularity_hits=1,
        candidate_hit_rate=0.5,
        popularity_hit_rate=0.25,
    )


def test_a_hidden_item_that_is_absent_from_the_training_history_is_a_miss() -> None:
    hold_out = hold_out_last_item(history_of(WORKED_HISTORY))

    # sam's hidden item n is the only item not listed for sam when k is large.
    hits = count_hits(fit_popularity(hold_out.train), hold_out, k=100)

    assert "n" not in hold_out.train.users_by_item
    assert hits == 3


def test_popularity_as_the_candidate_gives_two_equal_counts() -> None:
    comparison = compare_with_popularity(history_of(WORKED_HISTORY), fit_popularity, k=1)

    assert comparison.candidate_hits == comparison.popularity_hits == 1
    assert comparison.candidate_hit_rate == comparison.popularity_hit_rate


def test_both_fit_functions_are_given_only_the_training_history(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    history = history_of(WORKED_HISTORY)
    given_to_candidate: list[History] = []
    given_to_popularity: list[History] = []

    def fit_candidate(given: History) -> Scorer:
        given_to_candidate.append(given)
        return fit_item_similarity(given)

    def fit_recorded_popularity(given: History) -> Scorer:
        given_to_popularity.append(given)
        return fit_popularity(given)

    monkeypatch.setattr(comparison_module, "fit_popularity", fit_recorded_popularity)

    compare_with_popularity(history, fit_candidate, k=1)

    train = hold_out_last_item(history).train
    assert given_to_candidate == [train]
    assert given_to_popularity == [train]


def test_an_evaluation_in_which_no_user_has_two_items_raises_a_value_error() -> None:
    history = history_of({"ann": "a", "bob": "b"})

    with pytest.raises(ValueError, match="no user can be scored"):
        compare_with_popularity(history, fit_popularity, k=1)


@pytest.mark.parametrize("k", [0, -1])
def test_k_below_one_raises_a_value_error_that_names_the_value(k: int) -> None:
    history = history_of(WORKED_HISTORY)

    with pytest.raises(ValueError, match=rf"(?<![\d-]){k}(?!\d)"):
        compare_with_popularity(history, fit_popularity, k=k)


@dataclass(frozen=True)
class FirstLetterScorer:
    """A scorer written for the test: an earlier letter scores higher."""

    def score_items(self, user_id: str) -> Mapping[str, float]:
        return {letter: -float(ord(letter)) for letter in "abc"}


def hold_out_first_item(history: History) -> HoldOut:
    """A split written for the test: it hides each user's first item."""
    hidden = {
        user: items[0] for user, items in history.items_by_user.items() if len(items) > 1
    }
    kept = {
        user: "".join(items[1:] if user in hidden else items)
        for user, items in history.items_by_user.items()
    }
    return HoldOut(history_of(kept), hidden)


def test_a_scorer_and_a_split_written_in_a_test_work_through_the_comparison() -> None:
    # The split hides a from ann and bob, and leaves a with eve. Each then has the
    # candidates a (1 user) and c (3 users): the scorer lists a, popularity lists c.
    history = history_of(
        {
            "ann": "ab",
            "bob": "ab",
            "cat": "b",
            "eve": "a",
            "fay": "c",
            "gus": "c",
            "hal": "c",
        }
    )

    comparison = compare_with_popularity(
        history, lambda train: FirstLetterScorer(), k=1, split=hold_out_first_item
    )

    assert comparison.users_evaluated == 2
    assert comparison.candidate_hits == 2
    assert comparison.popularity_hits == 0
