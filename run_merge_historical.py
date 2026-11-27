
import argparse
import csv
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

from src.locations import CITIES

DATA_DIR = Path("data/processed")
START_MONTH = "2024-04"
END_MONTH = "2026-10"
EXPECTED_MONTHS = 31
HORIZONS = 3


def expected_record_count(timezone_name):
    """Calculate expected records using local calendar boundaries."""
    local_zone = ZoneInfo(timezone_name)

    start = datetime(
        2024, 4, 1, tzinfo=local_zone
    ).astimezone(timezone.utc)

    end = datetime(
        2026, 11, 1, tzinfo=local_zone
    ).astimezone(timezone.utc)

    hours = int((end - start).total_seconds() // 3600)
    return hours * HORIZONS


def merge_city(city):
    files = sorted(DATA_DIR.glob(
        f"historical_{city}_gfs_era5_????-??.csv"
    ))

    if len(files) != EXPECTED_MONTHS:
        raise ValueError(
            f"{city}: expected {EXPECTED_MONTHS} files, "
            f"found {len(files)}"
        )

    output = DATA_DIR / (
        f"{city}_gfs_era5_{START_MONTH}_{END_MONTH}.csv"
    )

    if output.exists():
        print(f"{city}: merged file already exists, skipping")
        return

    records = []

    for filename in files:
        with filename.open(newline="", encoding="utf-8") as f:
            records.extend(csv.DictReader(f))

    timezone_name = CITIES[city][2]
    expected = expected_record_count(timezone_name)

    if len(records) != expected:
        raise ValueError(
            f"{city}: expected {expected} records, "
            f"found {len(records)}"
        )

    # Mode "x" prevents overwriting existing files
    with output.open("x", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f, fieldnames=records[0].keys()
        )
        writer.writeheader()
        writer.writerows(records)

    print(
        f"{city}: merged {len(files)} files, "
        f"saved {len(records)} records"
    )


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--city",
        choices=[*CITIES, "all"],
        default="mannheim",
    )

    args = parser.parse_args()

    cities = CITIES if args.city == "all" else [args.city]

    for city in cities:
        merge_city(city)


if __name__ == "__main__":
    main()
