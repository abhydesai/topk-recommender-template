"""Tests of how a history is built from interactions (rules 7 and 8)."""

from topk_recommender.interaction_history import Interaction, build_history


def test_each_users_items_are_in_time_order_whatever_the_order_of_the_rows() -> None:
    interactions = [
        Interaction("ann", "c", 3.0),
        Interaction("ann", "a", 1.0),
        Interaction("bob", "b", 5.0),
        Interaction("ann", "b", 2.0),
        Interaction("bob", "a", 4.0),
    ]

    history = build_history(interactions)

    assert history.items_by_user == {"ann": ("a", "b", "c"), "bob": ("a", "b")}
    assert build_history(reversed(interactions)) == history


def test_a_repeated_pair_is_counted_once_at_its_earliest_time() -> None:
    interactions = [
        Interaction("ann", "a", 3.0),
        Interaction("ann", "b", 2.0),
        Interaction("ann", "a", 1.0),
    ]

    history = build_history(interactions)

    assert history.items_by_user == {"ann": ("a", "b")}


def test_rows_with_equal_timestamps_keep_their_file_order() -> None:
    interactions = [
        Interaction("ann", "b", 1.0),
        Interaction("ann", "a", 1.0),
        Interaction("ann", "c", 0.0),
    ]

    history = build_history(interactions)

    assert history.items_by_user == {"ann": ("c", "b", "a")}


def test_popularity_counts_distinct_users_and_not_rows() -> None:
    interactions = [
        Interaction("ann", "a", 1.0),
        Interaction("ann", "a", 2.0),
        Interaction("ann", "a", 3.0),
        Interaction("bob", "b", 1.0),
        Interaction("cat", "b", 1.0),
    ]

    history = build_history(interactions)

    assert history.users_by_item == {
        "a": frozenset({"ann"}),
        "b": frozenset({"bob", "cat"}),
    }


def test_no_interactions_give_an_empty_history() -> None:
    history = build_history([])

    assert history.items_by_user == {}
    assert history.users_by_item == {}
