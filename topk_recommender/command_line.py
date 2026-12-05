"""The two commands, and the one place that names the source, the fit and the split."""

import argparse
import json
import sys
from collections.abc import Sequence
from dataclasses import asdict
from pathlib import Path

from topk_recommender.compare_with_popularity import (
    compare_with_popularity,
    hold_out_last_item,
)
from topk_recommender.interaction_history import build_history
from topk_recommender.item_similarity_scorer import fit_item_similarity
from topk_recommender.read_interactions_csv import read_interactions_csv
from topk_recommender.recommend_top_k import recommend_top_k
from topk_recommender.swap_points import FitScorer, ReadInteractions, SplitHistory

# The three swap points. To replace one, name another implementation here.
READ_INTERACTIONS: ReadInteractions = read_interactions_csv
FIT_SCORER: FitScorer = fit_item_similarity
SPLIT_HISTORY: SplitHistory = hold_out_last_item


def main(argv: Sequence[str] | None = None) -> int:
    """Run one command and return its exit code: 0, or 1 for an input error."""
    arguments = _parse_arguments(argv)
    try:
        history = build_history(READ_INTERACTIONS(arguments.csv))
        if arguments.command == "recommend":
            scorer = FIT_SCORER(history)
            recommendations = recommend_top_k(
                scorer, history, arguments.user_id, arguments.k
            )
            result: object = [asdict(each) for each in recommendations]
        else:
            comparison = compare_with_popularity(
                history, FIT_SCORER, arguments.k, SPLIT_HISTORY
            )
            result = asdict(comparison)
    except ValueError as error:
        print(error, file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2))
    return 0


def _parse_arguments(argv: Sequence[str] | None) -> argparse.Namespace:
    """Read the command, the file, the user and k from the command line."""
    parser = argparse.ArgumentParser(
        prog="topk_recommender",
        description="Recommend items from a history of which users chose which items.",
    )
    commands = parser.add_subparsers(dest="command", required=True)

    recommend = commands.add_parser(
        "recommend", help="print the k best items one user has not chosen"
    )
    recommend.add_argument("csv", type=Path, help="the interactions file")
    recommend.add_argument("user_id", help="the user to recommend for")
    recommend.add_argument("--k", type=int, required=True, help="how many items")

    evaluate = commands.add_parser(
        "evaluate", help="print the scorer's hits beside the hits of popularity"
    )
    evaluate.add_argument("csv", type=Path, help="the interactions file")
    evaluate.add_argument("--k", type=int, required=True, help="the length of each list")

    return parser.parse_args(argv)
