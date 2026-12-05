"""Tests of the CSV reader (rule 17)."""

import codecs
from pathlib import Path

import pytest

from topk_recommender.interaction_history import Interaction
from topk_recommender.read_interactions_csv import read_interactions_csv

BYTE_ORDER_MARK = codecs.BOM_UTF8.decode("utf-8")


def write_csv(folder: Path, text: str) -> Path:
    """Write the text to a CSV file in the folder and return its path."""
    csv_path = folder / "interactions.csv"
    csv_path.write_text(text, encoding="utf-8")
    return csv_path


def test_every_row_is_read_and_other_columns_are_ignored(tmp_path: Path) -> None:
    csv_path = write_csv(
        tmp_path,
        "note,item_id,timestamp,user_id\nfirst,item one,10,ann\nsecond,b,2.5,böb\n",
    )

    assert read_interactions_csv(csv_path) == [
        Interaction("ann", "item one", 10.0),
        Interaction("böb", "b", 2.5),
    ]


def test_a_file_that_cannot_be_opened_raises_a_value_error_with_the_path(
    tmp_path: Path,
) -> None:
    missing = tmp_path / "no such file.csv"

    with pytest.raises(ValueError, match="no such file.csv"):
        read_interactions_csv(missing)


@pytest.mark.parametrize("missing_column", ["user_id", "item_id", "timestamp"])
def test_a_header_without_a_column_raises_a_value_error_with_its_name(
    tmp_path: Path, missing_column: str
) -> None:
    columns = [
        name for name in ("user_id", "item_id", "timestamp") if name != missing_column
    ]
    csv_path = write_csv(tmp_path, ",".join(columns) + "\nx,y\n")

    with pytest.raises(ValueError, match=missing_column):
        read_interactions_csv(csv_path)


def test_an_empty_file_raises_a_value_error(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="user_id"):
        read_interactions_csv(write_csv(tmp_path, ""))


@pytest.mark.parametrize(
    "bad_row",
    [
        ",a,1",  # a blank user_id
        "  ,a,1",  # a user_id of spaces only
        "ann,,1",  # a blank item_id
        "ann,a,",  # a blank timestamp
        "ann,a,soon",  # a timestamp that is not a number
        "ann,a,nan",  # a timestamp that is not finite
        "ann,a,inf",
        "ann",  # a row with too few values
    ],
)
def test_a_bad_row_raises_a_value_error_with_its_line(
    tmp_path: Path, bad_row: str
) -> None:
    csv_path = write_csv(tmp_path, f"user_id,item_id,timestamp\nann,a,1\n{bad_row}\n")

    with pytest.raises(ValueError, match="line 3"):
        read_interactions_csv(csv_path)


@pytest.mark.parametrize("byte_order_mark", [BYTE_ORDER_MARK, ""])
def test_a_file_is_read_with_or_without_a_byte_order_mark(
    tmp_path: Path, byte_order_mark: str
) -> None:
    csv_path = write_csv(
        tmp_path, byte_order_mark + "user_id,item_id,timestamp\nann,a,1\n"
    )

    assert read_interactions_csv(csv_path) == [Interaction("ann", "a", 1.0)]


def test_a_file_the_csv_module_rejects_raises_a_value_error_with_the_path(
    tmp_path: Path,
) -> None:
    # The csv module raises csv.Error for a field longer than its limit of 131,072.
    too_long = "x" * 200_000
    csv_path = write_csv(tmp_path, f"user_id,item_id,timestamp\nann,{too_long},1\n")

    with pytest.raises(ValueError, match="interactions.csv"):
        read_interactions_csv(csv_path)
