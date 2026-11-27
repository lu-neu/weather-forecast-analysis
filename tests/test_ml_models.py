
import unittest

import numpy as np
import pandas as pd

from src.ml_models import train_models


class TestMLModels(unittest.TestCase):

    def setUp(self):
        # Synthetic training data
        hours = np.arange(100)
        angles = 2 * np.pi * (hours % 24) / 24

        self.X = pd.DataFrame({
            "forecast_temperature": 10 + np.sin(angles),
            "horizon_hours": np.tile([24, 48, 72, 24], 25),
            "hour_sin": np.sin(angles),
            "hour_cos": np.cos(angles),
            "month_sin": np.zeros(100),
            "month_cos": np.ones(100),
        })

        self.y = pd.Series(
            1.0 + 0.5 * np.sin(angles)
        )

        self.params = {
            "max_iter": 20,
            "learning_rate": 0.05,
            "max_leaf_nodes": 7,
        }

    def test_model_predictions(self):
        models = train_models(
            self.X, self.y, self.params
        )

        self.assertEqual(
            set(models),
            {"Ridge", "Gradient Boosting"}
        )

        for model in models.values():
            predictions = model.predict(self.X)

            self.assertEqual(len(predictions), 100)
            self.assertTrue(
                np.isfinite(predictions).all()
            )

    def test_training_data_unchanged(self):
        original_X = self.X.copy(deep=True)
        original_y = self.y.copy(deep=True)

        train_models(self.X, self.y, self.params)

        pd.testing.assert_frame_equal(
            self.X, original_X
        )
        pd.testing.assert_series_equal(
            self.y, original_y
        )
