"""Tests of the two commands (rule 18)."""

import json
from dataclasses import asdict
from pathlib import Path

import pytest

from topk_recommender.command_line import main
from topk_recommender.compare_with_popularity import compare_with_popularity
from topk_recommender.interaction_history import build_history
from topk_recommender.item_similarity_scorer import fit_item_similarity
from topk_recommender.read_interactions_csv import read_interactions_csv
from topk_recommender.recommend_top_k import recommend_top_k

ROWS = (
    "user_id,item_id,timestamp\n"
    "ann,a,1\nann,b,2\n"
    "bob,a,1\nbob,c,2\n"
    "cat,b,1\ncat,c,2\ncat,d,3\n"
)


@pytest.fixture
def csv_path(tmp_path: Path) -> Path:
    """A small interactions file in a temporary folder."""
    path = tmp_path / "interactions.csv"
    path.write_text(ROWS, encoding="utf-8")
    return path


def test_recommend_prints_the_list_the_ranking_function_returns(
    csv_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    exit_code = main(["recommend", str(csv_path), "ann", "--k", "2"])

    history = build_history(read_interactions_csv(csv_path))
    expected = recommend_top_k(fit_item_similarity(history), history, "ann", k=2)
    assert exit_code == 0
    assert json.loads(capsys.readouterr().out) == [asdict(each) for each in expected]
    assert [each.item_id for each in expected] == ["c", "d"]


def test_evaluate_prints_the_fields_of_the_comparison(
    csv_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    exit_code = main(["evaluate", str(csv_path), "--k", "1"])

    history = build_history(read_interactions_csv(csv_path))
    expected = compare_with_popularity(history, fit_item_similarity, k=1)
    assert exit_code == 0
    assert json.loads(capsys.readouterr().out) == asdict(expected)


def test_a_missing_file_returns_1_with_a_message_and_no_result(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    exit_code = main(["recommend", str(tmp_path / "missing.csv"), "ann", "--k", "2"])

    printed = capsys.readouterr()
    assert exit_code == 1
    assert printed.out == ""
    assert "missing.csv" in printed.err


def test_k_below_one_returns_1_with_a_message_and_no_result(
    csv_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    exit_code = main(["evaluate", str(csv_path), "--k", "0"])

    printed = capsys.readouterr()
    assert exit_code == 1
    assert printed.out == ""
    assert "0" in printed.err
