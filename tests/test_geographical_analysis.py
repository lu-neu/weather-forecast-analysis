
import unittest

import pandas as pd

from src.geographical_analysis import split_geographical_data


class TestGeographicalAnalysis(unittest.TestCase):

    def test_berlin_split_and_gaps(self):
        data = pd.DataFrame({
            "target_time": [
                "2026-01-03T22:00:00Z",  # Jan 3, 23:00 local: gap
                "2026-01-03T23:00:00Z",  # Jan 4, 00:00 local: train
                "2026-05-03T21:00:00Z",  # May 3, 23:00 local: gap
                "2026-05-03T22:00:00Z",  # May 4, 00:00 local: test
            ],
        })

        train, test = split_geographical_data(
            data, "Europe/Berlin"
        )

        self.assertEqual(len(train), 1)
        self.assertEqual(len(test), 1)

        self.assertEqual(
            train["target_time"].iloc[0],
            pd.Timestamp("2026-01-03T23:00:00Z"),
        )

        self.assertEqual(
            test["target_time"].iloc[0],
            pd.Timestamp("2026-05-03T22:00:00Z"),
        )

    def test_singapore_boundaries(self):
        data = pd.DataFrame({
            "target_time": [
                "2026-05-03T15:00:00Z",  # May 3, 23:00 local
                "2026-05-03T16:00:00Z",  # May 4, 00:00 local
                "2026-10-31T15:00:00Z",  # Oct 31, 23:00 local
                "2026-10-31T16:00:00Z",  # Nov 1, 00:00 local
            ],
        })

        train, test = split_geographical_data(
            data, "Asia/Singapore"
        )

        self.assertEqual(len(train), 0)
        self.assertEqual(len(test), 2)

    def test_validation_and_no_mutation(self):
        data = pd.DataFrame({
            "target_time": ["2026-05-04T12:00:00Z"],
        })
        original = data.copy(deep=True)

        split_geographical_data(data, "Europe/Berlin")

        pd.testing.assert_frame_equal(data, original)

        with self.assertRaises(ValueError):
            split_geographical_data(
                pd.DataFrame(), "Europe/Berlin"
            )

        with self.assertRaises(ValueError):
            split_geographical_data(
                pd.DataFrame({"wrong_column": [1]}),
                "Europe/Berlin",
            )
