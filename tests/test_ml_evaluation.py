
import unittest
from math import sqrt

import pandas as pd

from src.ml_evaluation import evaluate_error_columns


class TestMLEvaluation(unittest.TestCase):

    def setUp(self):
        self.data = pd.DataFrame({
            "horizon_hours": [24, 24, 72, 72],
            "gfs_error": [2.0, -1.0, 5.0, -2.0],
            "ridge_error": [1.0, -2.0, 2.0, -1.0],
        })

        self.models = {
            "GFS": "gfs_error",
            "Ridge": "ridge_error",
        }

    def test_correct_metrics(self):
        results = evaluate_error_columns(
            self.data, self.models
        )

        self.assertEqual(len(results), 4)

        gfs_24 = results[
            (results["horizon_hours"] == 24)
            & (results["model"] == "GFS")
        ].iloc[0]

        # GFS errors at 24 h: +2 and -1
        self.assertAlmostEqual(gfs_24["bias"], 0.5)
        self.assertAlmostEqual(gfs_24["mae"], 1.5)
        self.assertAlmostEqual(gfs_24["rmse"], sqrt(2.5))

        gfs_72 = results[
            (results["horizon_hours"] == 72)
            & (results["model"] == "GFS")
        ].iloc[0]

        self.assertAlmostEqual(gfs_72["mae"], 3.5)
        self.assertAlmostEqual(gfs_72["rmse"], sqrt(14.5))

    def test_original_data_unchanged(self):
        original = self.data.copy(deep=True)

        evaluate_error_columns(self.data, self.models)

        pd.testing.assert_frame_equal(self.data, original)

    def test_invalid_data(self):
        with self.assertRaises(ValueError):
            evaluate_error_columns(
                pd.DataFrame(), self.models
            )

        with self.assertRaises(ValueError):
            evaluate_error_columns(self.data, {})

        with self.assertRaises(ValueError):
            evaluate_error_columns(
                self.data.drop(columns=["gfs_error"]),
                self.models
            )

        incomplete = self.data.copy()
        incomplete.loc[0, "gfs_error"] = None

        with self.assertRaises(ValueError):
            evaluate_error_columns(
                incomplete, self.models
            )
