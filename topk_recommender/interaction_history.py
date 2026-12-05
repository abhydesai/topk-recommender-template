"""The interactions a source returns, and the history that is built from them."""

from collections.abc import Iterable, Mapping
from dataclasses import dataclass


@dataclass(frozen=True)
class Interaction:
    """One user's choice of one item at one time."""

    user_id: str
    item_id: str
    timestamp: float


@dataclass(frozen=True)
class History:
    """Which items each user chose, and which users chose each item."""

    items_by_user: Mapping[str, tuple[str, ...]]  # distinct items, oldest first
    users_by_item: Mapping[str, frozenset[str]]  # its keys are every known item


def build_history(interactions: Iterable[Interaction]) -> History:
    """Build the history, with each user and item pair counted once at its first time."""
    # sorted is stable, so interactions with equal timestamps keep the order they came in.
    oldest_first = sorted(interactions, key=lambda interaction: interaction.timestamp)

    # A dict keeps its keys in the order they were added, so it holds each user's
    # distinct items oldest first.
    items_by_user: dict[str, dict[str, None]] = {}
    users_by_item: dict[str, set[str]] = {}
    for interaction in oldest_first:
        items_by_user.setdefault(interaction.user_id, {})[interaction.item_id] = None
        users_by_item.setdefault(interaction.item_id, set()).add(interaction.user_id)

    return History(
        items_by_user={user: tuple(items) for user, items in items_by_user.items()},
        users_by_item={item: frozenset(users) for item, users in users_by_item.items()},
    )
