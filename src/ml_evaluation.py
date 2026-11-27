
import pandas as pd


def evaluate_error_columns(
    data: pd.DataFrame,
    error_columns: dict[str, str],
) -> pd.DataFrame:
    """Evaluate forecast errors by model and horizon."""

    if data.empty:
        raise ValueError("Evaluation dataset must not be empty")

    if not error_columns:
        raise ValueError("No models specified")

    required = {"horizon_hours", *error_columns.values()}

    if not required.issubset(data.columns):
        raise ValueError("Required evaluation columns are missing")

    if data[list(required)].isna().any().any():
        raise ValueError("Evaluation data contains missing values")

    results = []

    for horizon, subset in data.groupby("horizon_hours"):
        for model_name, column in error_columns.items():
            errors = subset[column]

            results.append({
                "horizon_hours": horizon,
                "model": model_name,
                "bias": errors.mean(),
                "mae": errors.abs().mean(),
                "rmse": (errors.pow(2).mean()) ** 0.5,
            })

    return pd.DataFrame(results)
