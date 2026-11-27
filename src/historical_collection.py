from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo
import requests

FORECAST_URL = "https://previous-runs-api.open-meteo.com/v1/forecast"
REFERENCE_URL = "https://archive-api.open-meteo.com/v1/archive"


def fetch_historical_data(
    latitude: float,
    longitude: float,
    start_date: str,
    end_date: str,
    timezone: str = "Europe/Berlin",
) -> tuple[dict, dict]:
    """Fetch historical forecasts and reanalysis reference data."""

    start = date.fromisoformat(start_date)
    end = date.fromisoformat(end_date)

    if start > end:
        raise ValueError("start_date must not be after end_date")

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "timezone": timezone,
        "start_date": (start - timedelta(days=1)).isoformat(),
        "end_date": (end + timedelta(days=1)).isoformat(),
        "timeformat": "unixtime",
    }

    forecast_params = {
    **params,
    "models": "gfs_global",
    "hourly": [
        "temperature_2m_previous_day1",
        "temperature_2m_previous_day2",
        "temperature_2m_previous_day3",
    ],
}

    reference_params = {
    **params,
    "models": "era5",
    "hourly": "temperature_2m",
}

    forecast_response = requests.get(
        FORECAST_URL, params=forecast_params, timeout=30
    )
    forecast_response.raise_for_status()

    reference_response = requests.get(
        REFERENCE_URL, params=reference_params, timeout=30
    )
    reference_response.raise_for_status()

    forecasts = forecast_response.json()
    references = reference_response.json()

    times = forecasts["hourly"]["time"]

    if times != references["hourly"]["time"]:
        raise ValueError("Forecast and reference timestamps differ")

    local_zone = ZoneInfo(timezone)

    indices = [
        i for i, timestamp in enumerate(times)
        if start <= datetime.fromtimestamp(timestamp, local_zone).date() <= end
    ]

    if not indices:
        raise ValueError("No data found for requested period")

    for dataset in (forecasts, references):
        dataset["hourly"] = {
            name: [values[i] for i in indices]
            for name, values in dataset["hourly"].items()
        }

    return forecasts, references