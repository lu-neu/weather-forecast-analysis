
import argparse
from calendar import monthrange
from pathlib import Path
from src.locations import CITIES

from src.historical_collection import fetch_historical_data
from src.historical_processing import (
    build_historical_records,
    save_historical_records,
)

START = (2024, 4)
OUTPUT_DIR = Path("data/processed")


def iter_months(start, end):
    year, month = start

    while (year, month) <= end:
        yield year, month

        month += 1
        if month == 13:
            year += 1
            month = 1


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--city", choices=CITIES, required=True
    )
    parser.add_argument(
        "--end", default="2026-10"
    )
    args = parser.parse_args()

    latitude, longitude, timezone = CITIES[args.city]
    end = tuple(map(int, args.end.split("-")))

    if end < START or not 1 <= end[1] <= 12:
        raise ValueError("Invalid end month")

    for year, month in iter_months(START, end):
        month_id = f"{year}-{month:02d}"

        filename = OUTPUT_DIR / (
            f"historical_{args.city}_gfs_era5_{month_id}.csv"
        )

        if filename.exists():
            print(f"{args.city} {month_id}: Skipping existing file")
            continue

        last_day = monthrange(year, month)[1]

        forecasts, references = fetch_historical_data(
            latitude,
            longitude,
            f"{month_id}-01",
            f"{month_id}-{last_day:02d}",
            timezone=timezone,
        )

        records = build_historical_records(
            forecasts, references, args.city.capitalize()
        )

        if not records:
            raise ValueError(f"No records for {month_id}")

        missing = sum(
            r["forecast_temperature"] is None
            or r["reference_temperature"] is None
            for r in records
        )

        keys = [
            (r["target_time"], r["horizon_hours"])
            for r in records
        ]

        if len(keys) != len(set(keys)):
            raise ValueError(f"Duplicates in {month_id}")

        if missing:
            raise ValueError(
                f"{missing} incomplete records in {month_id}"
            )

        save_historical_records(records, filename)

        print(
            f"{args.city} {month_id}: "
            f"{len(records)} records saved"
        )


if __name__ == "__main__":
    main()
