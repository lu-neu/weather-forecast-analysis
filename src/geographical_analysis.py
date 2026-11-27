
import pandas as pd


def split_geographical_data(
    data: pd.DataFrame,
    timezone: str,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Create chronological training and test subsets.

    Training includes the M4 training and validation periods.
    Three-day gaps are excluded between the periods.
    Calendar boundaries are interpreted in local time.
    """
    if "target_time" not in data.columns or data.empty:
        raise ValueError("Missing timestamps or empty dataset")

    # Convert timestamps to timezone-aware UTC datetimes
    timestamps = pd.to_datetime(data["target_time"], utc=True)

    if timestamps.isna().any():
        raise ValueError("Timestamps contain missing values")

    local_time = timestamps.dt.tz_convert(timezone)

    def boundary(date):
        return pd.Timestamp(date, tz=timezone)

    train_mask = (
        (local_time < boundary("2026-01-01"))
        |
        (
            (local_time >= boundary("2026-01-04"))
            & (local_time < boundary("2026-05-01"))
        )
    )

    test_mask = (
        (local_time >= boundary("2026-05-04"))
        & (local_time < boundary("2026-11-01"))
    )

    # Return copies without modifying the original dataset
    prepared = data.copy()
    prepared["target_time"] = timestamps

    train = prepared.loc[train_mask].copy()
    test = prepared.loc[test_mask].copy()

    return train, test
