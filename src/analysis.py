
import pandas as pd


def calculate_error_metrics(data: pd.DataFrame) -> pd.DataFrame:
    """Calculate forecast error metrics by forecast horizon."""

    required_columns = [
        "horizon_hours",
        "forecast_temperature",
        "reference_temperature",
    ]

    if data.empty:
        raise ValueError("Dataset must not be empty")

    if not set(required_columns).issubset(data.columns):
        raise ValueError("Required columns are missing")

    if data[required_columns].isna().any().any():
        raise ValueError("Dataset contains missing values")

    df = data.copy()

    df["error"] = (
        df["forecast_temperature"]
        - df["reference_temperature"]
    )

    metrics = df.groupby("horizon_hours")["error"].agg(
        bias="mean",
        mae=lambda e: e.abs().mean(),
        rmse=lambda e: (e.pow(2).mean()) ** 0.5,
        count="count",
    )

    return metrics
