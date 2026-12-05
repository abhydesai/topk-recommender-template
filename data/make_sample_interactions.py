"""Write data/sample_interactions.csv: made-up users who choose mostly within a group."""

import csv
import random
from pathlib import Path

USERS = 200
ITEMS = 60
GROUPS = 5
SHARE_FROM_OWN_GROUP = 0.8
# Within a group some items are chosen more often, so popularity is a real baseline.
WEIGHTS_WITHIN_GROUP = (6, 5, 4, 3, 3, 2, 2, 2, 1, 1, 1, 1)
FIRST_TIMESTAMP = 1_700_000_000
SEED = 20261204


def make_rows(rng: random.Random) -> list[tuple[str, str, int]]:
    """Make each user's 6 to 12 distinct choices, as rows in time order."""
    items = [f"item_{number:02d}" for number in range(1, ITEMS + 1)]
    rng.shuffle(items)  # so an item's id does not show its group
    size = ITEMS // GROUPS
    groups = [items[start : start + size] for start in range(0, ITEMS, size)]

    rows = []
    for number in range(1, USERS + 1):
        own_group = rng.choice(groups)
        how_many = rng.randint(6, 12)
        chosen: list[str] = []
        while len(chosen) < how_many:
            if rng.random() < SHARE_FROM_OWN_GROUP:
                item = rng.choices(own_group, weights=WEIGHTS_WITHIN_GROUP)[0]
            else:
                item = rng.choice(items)
            if item not in chosen:
                chosen.append(item)
        timestamp = FIRST_TIMESTAMP + rng.randint(0, 30 * 86_400)
        for item in chosen:
            timestamp += rng.randint(60, 5 * 86_400)
            rows.append((f"user_{number:03d}", item, timestamp))
    return sorted(rows, key=lambda row: (row[2], row[0]))


def main() -> None:
    """Write the sample file beside this script."""
    rows = make_rows(random.Random(SEED))
    sample_path = Path(__file__).with_name("sample_interactions.csv")
    with sample_path.open("w", encoding="utf-8", newline="") as sample_file:
        writer = csv.writer(sample_file, lineterminator="\n")
        writer.writerow(("user_id", "item_id", "timestamp"))
        writer.writerows(rows)


if __name__ == "__main__":
    main()
