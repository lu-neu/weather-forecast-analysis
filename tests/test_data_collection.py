import unittest
import csv
from pathlib import Path
from tempfile import TemporaryDirectory
from datetime import datetime, timedelta, timezone
from src.data_collection import extract_forecasts
from src.data_collection import (
    extract_current_temperature,
    save_current_temperature,
)
from run_collection import validate_collection_time
from zoneinfo import ZoneInfo
from run_collection import validate_reference_alignment

from src.data_collection import save_forecast_records


class TestDataCollection(unittest.TestCase):

    def test_duplicate_prevention(self):
        """Saving the same forecast twice must not create duplicates."""

        record = {
            "location": "Mannheim",
            "retrieved_at": "2026-11-25T12:05:00+00:00",
            "reference_time": "2026-11-25T12:00:00+00:00",
            "target_time": "2026-11-26T12:00:00+00:00",
            "horizon_hours": 24,
            "forecast_temperature": 2.0,
            "source": "Open-Meteo Forecast API",
        }

        with TemporaryDirectory() as temp:
            filename = Path(temp) / "forecasts.csv"

            save_forecast_records([record], filename)
            save_forecast_records([record], filename)

            with open(filename, newline="") as file:
                rows = list(csv.DictReader(file))

            self.assertEqual(len(rows), 1)
    def test_forecast_horizons_dst(self):
        """Forecast horizons must remain exact across DST changes."""

        # One day before the October 2026 DST transition
        start = datetime(2026, 10, 24, 12, tzinfo=timezone.utc)

        times = [
            int((start + timedelta(hours=h)).timestamp())
            for h in range(73)
        ]

        # Simulated API response
        data = {
            "current": {"time": times[0] + 900},
            "hourly": {
                "time": times,
                "temperature_2m": [float(h) for h in range(73)],
            },
        }

        forecasts = extract_forecasts(data)

        for horizon in [24, 48, 72]:
            target = datetime.fromisoformat(
                forecasts[horizon]["target_time"]
            )

            difference = target - start
            self.assertEqual(
                difference, timedelta(hours=horizon)
            )

        # After the DST transition, Berlin uses UTC+1
        self.assertTrue(
            forecasts[24]["target_time"].endswith("+01:00")
        )

    
    def test_current_temperature(self):
        """Test temperature extraction and duplicate prevention."""

        timestamp = int(datetime(
            2026, 11, 25, 19, 45,
            tzinfo=timezone.utc
        ).timestamp())

        data = {
            "current": {
                "time": timestamp,
                "temperature_2m": -0.2,
            }
        }

        record = extract_current_temperature(data, "Mannheim")

        self.assertEqual(record["temperature"], -0.2)
        self.assertEqual(record["location"], "Mannheim")
        self.assertEqual(
            datetime.fromisoformat(record["valid_time"]).timestamp(),
            timestamp,
        )

        with TemporaryDirectory() as temp:
            filename = Path(temp) / "temperatures.csv"

            save_current_temperature(record, filename)
            save_current_temperature(record, filename)

            with open(filename, newline="") as file:
                rows = list(csv.DictReader(file))

            self.assertEqual(len(rows), 1)
    def test_collection_time_validation(self):
        """Check scheduled hours and API data freshness."""

        tz = ZoneInfo("Europe/Berlin")

        # Scheduled run at 06:05
        run_time = datetime(2026, 11, 25, 6, 5, tzinfo=tz)
        api_time = datetime(2026, 11, 25, 6, 0, tzinfo=tz)

        # Correct API time: should pass
        validate_collection_time(
            int(api_time.timestamp()), run_time
        )

        # Outdated API data: should fail
        old_api_time = datetime(
            2026, 11, 25, 5, 45, tzinfo=tz
        )

        with self.assertRaises(ValueError):
            validate_collection_time(
                int(old_api_time.timestamp()), run_time
            )

        # Execution outside scheduled hours: should fail
        wrong_run_time = datetime(
            2026, 11, 25, 7, 5, tzinfo=tz
        )

        with self.assertRaises(ValueError):
            validate_collection_time(
                int(api_time.timestamp()), wrong_run_time
            )
    def test_reference_alignment(self):
        """Current temperature must match the reference hour."""

        records = [{
            "reference_time": "2026-11-25T06:00:00+00:00"
        }]

        current = {
            "valid_time": "2026-11-25T07:00:00+01:00"
        }

        # Same instant, different timezones
        validate_reference_alignment(records, current)

        # Fifteen-minute difference must fail
        current["valid_time"] = "2026-11-25T07:15:00+01:00"

        with self.assertRaises(ValueError):
            validate_reference_alignment(records, current)


if __name__ == "__main__":
    unittest.main()