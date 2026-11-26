
import unittest
from math import sqrt

import pandas as pd

from src.analysis import calculate_error_metrics


class TestAnalysis(unittest.TestCase):

    def setUp(self):
        self.data = pd.DataFrame({
            "horizon_hours": [24, 24, 72, 72],
            "forecast_temperature": [12.0, 9.0, 15.0, 8.0],
            "reference_temperature": [10.0, 10.0, 10.0, 10.0],
        })

    def test_correct_metrics(self):
        metrics = calculate_error_metrics(self.data)

        # 24 h errors: +2 and -1
        self.assertAlmostEqual(metrics.loc[24, "bias"], 0.5)
        self.assertAlmostEqual(metrics.loc[24, "mae"], 1.5)
        self.assertAlmostEqual(metrics.loc[24, "rmse"], sqrt(2.5))
        self.assertEqual(metrics.loc[24, "count"], 2)

        # 72 h errors: +5 and -2
        self.assertAlmostEqual(metrics.loc[72, "bias"], 1.5)
        self.assertAlmostEqual(metrics.loc[72, "mae"], 3.5)
        self.assertAlmostEqual(metrics.loc[72, "rmse"], sqrt(14.5))

    def test_original_data_unchanged(self):
        original = self.data.copy(deep=True)

        calculate_error_metrics(self.data)

        pd.testing.assert_frame_equal(self.data, original)

    def test_invalid_data(self):
        with self.assertRaises(ValueError):
            calculate_error_metrics(pd.DataFrame())

        with self.assertRaises(ValueError):
            calculate_error_metrics(
                self.data.drop(columns=["forecast_temperature"])
            )

        incomplete = self.data.copy()
        incomplete.loc[0, "forecast_temperature"] = None

        with self.assertRaises(ValueError):
            calculate_error_metrics(incomplete)
