
import unittest

import pandas as pd

from src.ml_features import make_features


class TestMLFeatures(unittest.TestCase):

    def test_feature_values(self):
        # 05:00 UTC corresponds to 06:00 in Berlin in January
        data = pd.DataFrame({
            "target_time": pd.to_datetime(
                ["2026-01-15T05:00:00Z"], utc=True
            ),
            "forecast_temperature": [10.0],
            "horizon_hours": [24],
        })

        features = make_features(data)

        self.assertEqual(features.shape, (1, 6))
        self.assertEqual(features.iloc[0]["forecast_temperature"], 10.0)
        self.assertEqual(features.iloc[0]["horizon_hours"], 24)

        # At 06:00: sin(2*pi*6/24) = 1
        self.assertAlmostEqual(features.iloc[0]["hour_sin"], 1.0)
        self.assertAlmostEqual(features.iloc[0]["hour_cos"], 0.0)

    def test_dst_transition(self):
        # Both UTC timestamps correspond to 02:00 local time
        # during the autumn clock change
        data = pd.DataFrame({
            "target_time": pd.to_datetime([
                "2026-10-25T00:00:00Z",
                "2026-10-25T01:00:00Z",
            ], utc=True),
            "forecast_temperature": [10.0, 11.0],
            "horizon_hours": [24, 24],
        })

        features = make_features(data)

        # The two local hours have identical cyclic features
        self.assertAlmostEqual(
            features.iloc[0]["hour_sin"],
            features.iloc[1]["hour_sin"]
        )
        self.assertAlmostEqual(
            features.iloc[0]["hour_cos"],
            features.iloc[1]["hour_cos"]
        )

        self.assertEqual(len(features), 2)

    def test_invalid_data(self):
        data = pd.DataFrame({
            "target_time": pd.to_datetime(
                ["2026-01-15T05:00:00Z"], utc=True
            ),
            "forecast_temperature": [10.0],
            "horizon_hours": [24],
        })

        # Missing required column
        with self.assertRaises(ValueError):
            make_features(
                data.drop(columns=["forecast_temperature"])
            )

        # Missing temperature
        incomplete = data.copy()
        incomplete.loc[0, "forecast_temperature"] = None

        with self.assertRaises(ValueError):
            make_features(incomplete)

    def test_tokyo_timezone(self):
        # 03:00 UTC corresponds to 12:00 in Tokyo
        data = pd.DataFrame({
            "target_time": pd.to_datetime(
                ["2026-01-15T03:00:00Z"], utc=True
            ),
            "forecast_temperature": [10.0],
            "horizon_hours": [24],
        })

        features_tokyo = make_features(
            data, timezone="Asia/Tokyo"
        )

        self.assertAlmostEqual(
            features_tokyo.iloc[0]["hour_sin"], 0.0
        )
        self.assertAlmostEqual(
            features_tokyo.iloc[0]["hour_cos"], -1.0
        )

        features_berlin = make_features(data)

        self.assertNotAlmostEqual(
            features_tokyo.iloc[0]["hour_cos"],
            features_berlin.iloc[0]["hour_cos"],
        )
