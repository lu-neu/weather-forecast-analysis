from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = PROJECT_ROOT / "data/raw/weather_data_snapshot_2026-10-16.csv"

TEMPERATURE_COLUMNS = [
    "observed_temperature",
    "forecast_24h",
    "forecast_48h",
    "forecast_72h",
]


def main():
    df = pd.read_csv(DATA_FILE)

    # 1. Check columns
    required = {"target_time", *TEMPERATURE_COLUMNS}
    missing_columns = required - set(df.columns)

    if missing_columns:
        raise ValueError(f"Missing columns: {sorted(missing_columns)}")

    # 2. Check timestamps
    df["target_time"] = pd.to_datetime(
        df["target_time"], errors="coerce"
    )

    print(f"Rows: {len(df)}")
    print(f"Invalid timestamps: {df['target_time'].isna().sum()}")
    print(f"Duplicate timestamps: {df['target_time'].dropna().duplicated().sum()}")

    valid_hours = df["target_time"].dt.hour.isin([0, 6, 12, 18])
    invalid_hours = (~valid_hours & df["target_time"].notna()).sum()
    print(f"Unexpected hours: {invalid_hours}")

    # 3. Check temperature values
    for column in TEMPERATURE_COLUMNS:
        original = df[column]
        numeric = pd.to_numeric(original, errors="coerce")
        nonnumeric = (original.notna() & numeric.isna()).sum()

        df[column] = numeric
        print(
            f"{column}: {numeric.isna().sum()} missing, "
            f"{nonnumeric} nonnumeric"
        )

    # 4. Count complete observations
    complete = df.dropna(
        subset=["target_time", *TEMPERATURE_COLUMNS]
    )

    print(f"Complete rows: {len(complete)}")
    print(f"First timestamp: {df['target_time'].min()}")
    print(f"Last timestamp: {df['target_time'].max()}")

    # 5. Check historical timestamp completeness
    historical = df[df["observed_temperature"].notna()].copy()

    expected_times = pd.date_range(
        start=historical["target_time"].min(),
        end=historical["target_time"].max(),
        freq="6h"
    )

    missing_times = expected_times.difference(
        pd.DatetimeIndex(historical["target_time"])
    )

    print(f"\nMissing historical timestamps: {len(missing_times)}")

    # 6. Missing values by month
    missing_by_month = (
        historical.groupby(historical["target_time"].dt.to_period("M"))
        [TEMPERATURE_COLUMNS]
        .apply(lambda x: x.isna().sum())
    )

    print("\nMissing values by month:")
    print(missing_by_month[missing_by_month.sum(axis=1) > 0])

    # 6. Missing values by month
    missing_by_month = (
        df.groupby(df["target_time"].dt.to_period("M"))
        [TEMPERATURE_COLUMNS]
        .apply(lambda x: x.isna().sum())
    )

    # 7. Temperature plausibility
    print("\nTemperature plausibility:")

    for column in TEMPERATURE_COLUMNS:
        values = df[column].dropna()

        suspicious = values[
            (values < -30) | (values > 50)
        ]

        print(
            f"{column}: "
            f"min={values.min():.1f}°C, "
            f"max={values.max():.1f}°C, "
            f"suspicious={len(suspicious)}"
        )

if __name__ == "__main__":
    main()