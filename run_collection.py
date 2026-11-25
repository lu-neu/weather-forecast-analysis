import argparse
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from src.data_collection import (
    fetch_forecast,
    extract_forecasts,
    build_forecast_records,
    save_forecast_records,
    extract_current_temperature,
    save_current_temperature,
)

PROJECT_ROOT = Path(__file__).resolve().parent
OUTPUT_FILE = PROJECT_ROOT / "data/raw/forecast_runs.csv"
TEMPERATURE_FILE = (
    PROJECT_ROOT / "data/raw/current_temperatures.csv"
)

LATITUDE = 49.4
LONGITUDE = 8.6
LOCATION = "Mannheim"

def validate_collection_time(api_timestamp: int, run_time: datetime) -> None:
    """Validate collection hour and API data freshness."""

    timezone = ZoneInfo("Europe/Berlin")
    api_time = datetime.fromtimestamp(api_timestamp, tz=timezone)
    run_time = run_time.astimezone(timezone)

    if run_time.hour not in {0, 6, 12, 18}:
        raise ValueError("Outside scheduled collection hours.")

    if (
        api_time.date() != run_time.date()
        or api_time.hour != run_time.hour
    ):
        raise ValueError("API data does not match collection hour.")

def validate_reference_alignment(
    records: list[dict],
    current_record: dict,
) -> None:
    """Check whether current temperature matches the reference hour."""

    reference_time = datetime.fromisoformat(
        records[0]["reference_time"]
    )

    valid_time = datetime.fromisoformat(
        current_record["valid_time"]
    )

    if reference_time != valid_time:
        raise ValueError(
            f"Temperature timestamp {valid_time} "
            f"does not match reference hour {reference_time}"
        )

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    # 1. Fetch weather data
    data = fetch_forecast(LATITUDE, LONGITUDE)

    # 2. Extract forecasts
    forecasts = extract_forecasts(data)

    # 3. Build structured records
    records = build_forecast_records(
        data, forecasts, LOCATION
    )

    current_record = extract_current_temperature(
        data, LOCATION
    )

    reference_time = datetime.fromtimestamp(
        data["current"]["time"],
        tz=ZoneInfo("Europe/Berlin"),
    )
    run_time = datetime.now(ZoneInfo("Europe/Berlin"))

    # 4. Validate collection time
    if not args.dry_run:
        validate_collection_time(
            data["current"]["time"],
            run_time
        )
        validate_reference_alignment(
            records, current_record
        )

    print(f"API reference time: {reference_time.isoformat()}")

    # 5. Test or save
    if args.dry_run:
        for record in records:
            print(record)

        print(current_record)
        print("Dry run: no data saved.")

    else:
        save_forecast_records(records, OUTPUT_FILE)
        save_current_temperature(
            current_record, TEMPERATURE_FILE
        )

        print(f"Saved forecasts to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()