"""The types of the three swap points: the source, the fit function and the split."""

from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

from topk_recommender.interaction_history import History, Interaction


class Scorer(Protocol):
    """What a fit function returns: scores of items for one user."""

    def score_items(self, user_id: str) -> Mapping[str, float]:
        """Return a finite score per item, and raise no error for an unknown user.

        An item left out has a score of zero.
        """
        ...


@dataclass(frozen=True)
class HoldOut:
    """A training history, and the one item hidden from it for each scored user."""

    train: History
    held_out_item_by_user: Mapping[str, str]


ReadInteractions = Callable[[Path], Iterable[Interaction]]
FitScorer = Callable[[History], Scorer]
SplitHistory = Callable[[History], HoldOut]
