from datetime import datetime, timezone
import csv
from pathlib import Path


def build_historical_records(forecasts, references, location):
    """Convert historical API data into long-format records."""

    forecast_hourly = forecasts["hourly"]
    reference_hourly = references["hourly"]

    times = forecast_hourly["time"]

    if times != reference_hourly["time"]:
        raise ValueError("Timestamps do not match")

    horizon_columns = {
        24: "temperature_2m_previous_day1",
        48: "temperature_2m_previous_day2",
        72: "temperature_2m_previous_day3",
    }

    records = []

    for i, timestamp in enumerate(times):
        target_time = datetime.fromtimestamp(
            timestamp, timezone.utc
        ).isoformat(timespec="minutes")

        for horizon, column in horizon_columns.items():
            records.append({
                "location": location,
                "target_time": target_time,
                "horizon_hours": horizon,
                "forecast_temperature": forecast_hourly[column][i],
                "reference_temperature": reference_hourly["temperature_2m"][i],
                "forecast_source": "GFS Global (Open-Meteo Previous Runs API)",
                "reference_source": "ERA5 (Open-Meteo Historical Archive)",
            })

    return records

def save_historical_records(records, filename):
    """Save historical records without overwriting existing files."""

    if not records:
        raise ValueError("No records to save")

    path = Path(filename)
    path.parent.mkdir(parents=True, exist_ok=True)

    # Mode "x" prevents overwriting existing files
    with path.open("x", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file, fieldnames=records[0].keys()
        )
        writer.writeheader()
        writer.writerows(records)

    return len(records)