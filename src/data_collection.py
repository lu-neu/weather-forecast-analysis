
import time
import requests
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
import csv
from pathlib import Path

FORECAST_URL = "https://api.open-meteo.com/v1/forecast"


def fetch_forecast(latitude: float, longitude: float) -> dict:
    """Fetch current temperature and hourly forecasts from Open-Meteo."""

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": "temperature_2m",
        "hourly": "temperature_2m",
        "timezone": "Europe/Berlin",
	"timeformat": "unixtime",
    }

    for attempt in range(1, 4):
        try:
            response = requests.get(
                FORECAST_URL,
                params=params,
                timeout=10,
            )
            response.raise_for_status()

            data = response.json()

            if "current" not in data or "hourly" not in data:
                raise ValueError("Unexpected API response structure")

            return data

        except (requests.RequestException, ValueError) as error:
            if attempt == 3:
                raise RuntimeError(
                    "Could not retrieve weather data"
                ) from error

            time.sleep(30)

def extract_forecasts(data: dict) -> dict:
    """Extract forecasts at 24, 48 and 72 hours."""

    times = data["hourly"]["time"]
    temperatures = data["hourly"]["temperature_2m"]

    # Round current timestamp down to the full hour
    current_time = data["current"]["time"]
    current_hour = current_time - current_time % 3600

    time_indices = {
        timestamp: i for i, timestamp in enumerate(times)
    }

    forecasts = {}

    for horizon in [24, 48, 72]:
        target = current_hour + horizon * 3600

        if target not in time_indices:
            raise ValueError(
                f"Missing forecast for horizon {horizon}h"
            )

        index = time_indices[target]

        local_time = datetime.fromtimestamp(
            target,
            tz=ZoneInfo("Europe/Berlin")
        )

        forecasts[horizon] = {
            "target_time": local_time.isoformat(timespec="minutes"),
            "temperature": temperatures[index],
        }

    return forecasts

def build_forecast_records(data: dict, forecasts: dict, location: str) -> list[dict]:
    """Convert forecasts into structured records."""

    retrieved_at = datetime.now(timezone.utc).isoformat(timespec="seconds")

    current_time = data["current"]["time"]
    reference_hour = current_time - current_time % 3600

    reference_time = datetime.fromtimestamp(
        reference_hour, tz=timezone.utc
    ).isoformat(timespec="seconds")

    records = []

    for horizon, forecast in forecasts.items():
        records.append({
            "location": location,
            "retrieved_at": retrieved_at,
            "reference_time": reference_time,
            "target_time": forecast["target_time"],
            "horizon_hours": horizon,
            "forecast_temperature": forecast["temperature"],
            "source": "Open-Meteo Forecast API",
        })

    return records

def save_forecast_records(records: list[dict], filename: Path) -> None:
    """Append forecasts without creating duplicate records."""

    if not records:
        return

    filename.parent.mkdir(parents=True, exist_ok=True)

    fieldnames = list(records[0].keys())
    key_fields = ("location", "reference_time", "horizon_hours", "source")

    existing_keys = set()
    file_exists = filename.exists() and filename.stat().st_size > 0

    if file_exists:
        with open(filename, "r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)

            if reader.fieldnames != fieldnames:
                raise ValueError("CSV schema does not match.")

            for row in reader:
                key = tuple(row[field] for field in key_fields)
                existing_keys.add(key)

    new_records = []

    for record in records:
        key = tuple(str(record[field]) for field in key_fields)

        if key not in existing_keys:
            new_records.append(record)
            existing_keys.add(key)

    if not new_records:
        return

    with open(filename, "a", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)

        if not file_exists:
            writer.writeheader()

        writer.writerows(new_records)

def extract_current_temperature(data: dict, location: str) -> dict:
    """Extract the current model-based temperature."""

    current = data["current"]

    valid_time = datetime.fromtimestamp(
        current["time"], tz=timezone.utc
    )

    return {
        "location": location,
        "retrieved_at": datetime.now(timezone.utc).isoformat(
            timespec="seconds"
        ),
        "valid_time": valid_time.isoformat(timespec="seconds"),
        "temperature": current["temperature_2m"],
        "source": "Open-Meteo Forecast API (current)",
    }

def save_current_temperature(record: dict, filename: Path) -> None:
    """Save current temperature without duplicate records."""

    filename.parent.mkdir(parents=True, exist_ok=True)

    fieldnames = list(record.keys())
    key_fields = ("location", "valid_time", "source")

    existing_keys = set()
    file_exists = filename.exists() and filename.stat().st_size > 0

    if file_exists:
        with open(filename, "r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)

            if reader.fieldnames != fieldnames:
                raise ValueError("CSV schema does not match.")

            for row in reader:
                existing_keys.add(tuple(row[k] for k in key_fields))

    key = tuple(str(record[k]) for k in key_fields)

    if key in existing_keys:
        return

    with open(filename, "a", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)

        if not file_exists:
            writer.writeheader()

        writer.writerow(record)

