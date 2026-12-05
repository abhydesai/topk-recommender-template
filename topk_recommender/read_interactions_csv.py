"""The built source: interactions read from a CSV file."""

import csv
import math
from collections.abc import Sequence
from pathlib import Path

from topk_recommender.interaction_history import Interaction

REQUIRED_COLUMNS = ("user_id", "item_id", "timestamp")


def read_interactions_csv(csv_path: Path) -> list[Interaction]:
    """Read every row of the file as an interaction, or raise ValueError for bad input."""
    try:
        # utf-8-sig drops a byte-order mark at the start, and reads a file without one.
        with csv_path.open(encoding="utf-8-sig", newline="") as csv_file:
            reader = csv.DictReader(csv_file)
            _check_header(reader.fieldnames or [], csv_path)
            return [_read_row(row, reader.line_num, csv_path) for row in reader]
    except OSError as error:
        raise ValueError(f"cannot open {csv_path}: {error.strerror}") from error
    except csv.Error as error:
        raise ValueError(f"cannot read {csv_path}: {error}") from error


def _check_header(columns: Sequence[str], csv_path: Path) -> None:
    """Raise ValueError when the header lacks a required column."""
    for required in REQUIRED_COLUMNS:
        if required not in columns:
            raise ValueError(f"{csv_path} has no column named {required}")


def _read_row(row: dict[str, str | None], line: int, csv_path: Path) -> Interaction:
    """Turn one row into an interaction, or raise ValueError that names its line."""
    # A row with too few values has None for the columns it lacks.
    user_id = row["user_id"] or ""
    item_id = row["item_id"] or ""
    for column, value in (("user_id", user_id), ("item_id", item_id)):
        if not value.strip():
            raise ValueError(f"{csv_path}, line {line}: {column} is blank")
    return Interaction(
        user_id, item_id, _read_timestamp(row["timestamp"], line, csv_path)
    )


def _read_timestamp(text: str | None, line: int, csv_path: Path) -> float:
    """Read a finite number, or raise ValueError that names the line."""
    try:
        timestamp = float(text or "")
    except ValueError:
        timestamp = math.nan
    if not math.isfinite(timestamp):
        raise ValueError(
            f"{csv_path}, line {line}: timestamp {text!r} is not a finite number"
        )
    return timestamp
