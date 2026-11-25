import unittest
from datetime import datetime, timezone

from src.historical_processing import build_historical_records


class TestHistoricalProcessing(unittest.TestCase):

    def test_dst_transition(self):
        # Two distinct UTC hours during the autumn clock change
        times = [
            int(datetime(2026, 10, 25, 0, tzinfo=timezone.utc).timestamp()),
            int(datetime(2026, 10, 25, 1, tzinfo=timezone.utc).timestamp()),
        ]

        forecasts = {
            "hourly": {
                "time": times,
                "temperature_2m_previous_day1": [10.0, 11.0],
                "temperature_2m_previous_day2": [9.0, 10.0],
                "temperature_2m_previous_day3": [8.0, 9.0],
            }
        }

        references = {
            "hourly": {
                "time": times,
                "temperature_2m": [10.5, 11.5],
            }
        }

        records = build_historical_records(
            forecasts, references, "Mannheim"
        )

        self.assertEqual(len(records), 6)

        # Both UTC hours must remain distinct
        self.assertNotEqual(
            records[0]["target_time"],
            records[3]["target_time"]
        )

        # Verify the three forecast horizons
        self.assertEqual(
            [r["horizon_hours"] for r in records[:3]],
            [24, 48, 72]
        )

    def test_mismatched_timestamps(self):
        forecasts = {"hourly": {"time": [1000]}}
        references = {"hourly": {"time": [2000]}}

        with self.assertRaises(ValueError):
            build_historical_records(
                forecasts, references, "Mannheim"
            )