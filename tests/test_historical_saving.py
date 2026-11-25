import csv
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from src.historical_processing import save_historical_records


class TestHistoricalSaving(unittest.TestCase):

    def test_save_and_prevent_overwriting(self):
        records = [{
            "location": "Mannheim",
            "target_time": "2026-10-01T00:00+00:00",
            "horizon_hours": 24,
            "forecast_temperature": 10.0,
            "reference_temperature": 9.5,
        }]

        with TemporaryDirectory() as tempdir:
            path = Path(tempdir) / "test.csv"

            # Saving should succeed
            count = save_historical_records(records, path)
            self.assertEqual(count, 1)

            # Saved data should be readable
            with path.open(newline="", encoding="utf-8") as file:
                saved = list(csv.DictReader(file))

            self.assertEqual(len(saved), 1)
            self.assertEqual(saved[0]["location"], "Mannheim")

            # Existing files must not be overwritten
            with self.assertRaises(FileExistsError):
                save_historical_records(records, path)

    def test_empty_records(self):
        with TemporaryDirectory() as tempdir:
            path = Path(tempdir) / "test.csv"

            with self.assertRaises(ValueError):
                save_historical_records([], path)