
import numpy as np
import pandas as pd


def make_features(
    data: pd.DataFrame,
    timezone: str = "Europe/Berlin",
) -> pd.DataFrame:
    """Create ML features from forecast information."""

    required_columns = [
        "target_time",
        "forecast_temperature",
        "horizon_hours",
    ]

    if not set(required_columns).issubset(data.columns):
        raise ValueError("Required feature columns are missing")

    if data[required_columns].isna().any().any():
        raise ValueError("Feature data contains missing values")

    # Convert UTC timestamps to local time
    local_time = data["target_time"].dt.tz_convert(timezone)
    hour = local_time.dt.hour
    month = local_time.dt.month

    # Create cyclic time features
    features = pd.DataFrame({
        "forecast_temperature": data["forecast_temperature"],
        "horizon_hours": data["horizon_hours"],
        "hour_sin": np.sin(2 * np.pi * hour / 24),
        "hour_cos": np.cos(2 * np.pi * hour / 24),
        "month_sin": np.sin(2 * np.pi * (month - 1) / 12),
        "month_cos": np.cos(2 * np.pi * (month - 1) / 12),
    }, index=data.index)

    return features
