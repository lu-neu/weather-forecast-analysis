
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge
from sklearn.ensemble import HistGradientBoostingRegressor


def train_models(X_train, y_train, boosting_params):
    """Train Ridge and Gradient Boosting models."""

    # Ridge Regression with feature standardization
    ridge = make_pipeline(
        StandardScaler(),
        Ridge(alpha=1.0)
    )

    # Histogram-based Gradient Boosting
    boosting = HistGradientBoostingRegressor(
        **boosting_params,
        l2_regularization=1.0,
        early_stopping=False,
        random_state=42
    )

    # Fit both models on the supplied training data
    ridge.fit(X_train, y_train)
    boosting.fit(X_train, y_train)

    return {
        "Ridge": ridge,
        "Gradient Boosting": boosting,
    }
