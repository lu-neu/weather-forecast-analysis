from calendar import monthrange
from pathlib import Path

from src.historical_collection import fetch_historical_data
from src.historical_processing import (
    build_historical_records,
    save_historical_records,
)

START = (2024, 4)
END = (2026, 10)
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
    for year, month in iter_months(START, END):
        month_id = f"{year}-{month:02d}"
        filename = OUTPUT_DIR / (
            f"historical_mannheim_gfs_era5_{month_id}.csv"
        )

        if filename.exists():
            print(f"{month_id}: Already saved, skipping")
            continue

        last_day = monthrange(year, month)[1]

        forecasts, references = fetch_historical_data(
            49.4,
            8.6,
            f"{month_id}-01",
            f"{month_id}-{last_day:02d}",
        )

        records = build_historical_records(
            forecasts, references, "Mannheim"
        )

        if not records:
            raise ValueError(f"No records for {month_id}")

        missing = sum(
            record["forecast_temperature"] is None
            or record["reference_temperature"] is None
            for record in records
        )

        keys = [
            (record["target_time"], record["horizon_hours"])
            for record in records
        ]

        if len(keys) != len(set(keys)):
            raise ValueError(f"Duplicate records in {month_id}")

        save_historical_records(records, filename)

        print(
            f"{month_id}: {len(records)} records saved, "
            f"{missing} incomplete"
        )


if __name__ == "__main__":
    main()