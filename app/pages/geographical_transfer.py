from pathlib import Path
from app.city_selector import city_selector
import pandas as pd
import streamlit as st


DATA_DIR = Path(__file__).resolve().parents[1] / "data"


@st.cache_data
def load_transfer_data():
    comparison = pd.read_csv(
        DATA_DIR / "model_comparison.csv"
    )
    bootstrap = pd.read_csv(
        DATA_DIR / "transfer_bootstrap.csv"
    )
    return comparison, bootstrap


comparison, bootstrap = load_transfer_data()

st.title("Geographical Model Transfer")

st.markdown(
    "Explore how Ridge Regression and Gradient Boosting "
    "models trained in Mannheim perform across seven cities."
)

st.sidebar.subheader("Transfer Settings")
st.sidebar.caption("Select cities")

selected_cities = city_selector(comparison["city"].unique(), "transfer_city_")

horizon = st.radio(
    "Forecast horizon",
    options=[72, 48, 24],
    format_func=lambda h: f"{h} h",
    horizontal=True,
)

if selected_cities:
    transfer = comparison.loc[
        comparison["city"].isin(selected_cities)
        & (comparison["horizon"] == horizon),
        [
            "city",
            "GFS",
            "Ridge transfer",
            "Gradient Boosting transfer",
        ],
    ].copy()

    # Keep absolute MAE values before calculating improvements
    mae_values = (
        transfer.set_index("city")[
            ["GFS", "Ridge transfer", "Gradient Boosting transfer"]
        ]
        .reindex(selected_cities)
    )

    mae_values.index = mae_values.index.str.title()

    models = [
        "Ridge transfer",
        "Gradient Boosting transfer",
    ]

    for model in models:
        transfer[model] = (
            (transfer["GFS"] - transfer[model])
            / transfer["GFS"]
            * 100
        )

    heatmap = (
        transfer.set_index("city")[models]
        .reindex(selected_cities)
    )

    heatmap.index = heatmap.index.str.title()
    heatmap.index.name = "City"

    color_limit = max(heatmap.abs().max().max(), 1)

    mae_col, improvement_col = st.columns(
        [1.1, 1],
        gap="large",
    )

    with mae_col:
        st.subheader("Absolute Forecast Error")
        st.caption("MAE in Kelvin · Lower is better")

        # Use explicit model names in the chart legend
        mae_chart_data = mae_values.rename(
            columns={
                "GFS": "GFS (Original)",
                "Ridge transfer": "Ridge (Mannheim)",
                "Gradient Boosting transfer": "Boosting (Mannheim)",
            }
        )

        st.bar_chart(
            mae_chart_data,
            horizontal=True,
            stack=False,
            sort=False,
            height=340,
            color=[
                "#476D9B",  # GFS
                "#E69B48",  # Ridge
                "#8A6BC1",  # Boosting
            ],
        )

    with improvement_col:
        st.subheader("MAE Improvement vs. GFS")
        st.caption(
            "Positive = improvement · Negative = deterioration"
        )

        st.dataframe(
            heatmap.style
            .background_gradient(
                cmap="RdYlGn",
                vmin=-color_limit,
                vmax=color_limit,
            )
            .format("{:+.1f}%"),
            use_container_width=True,
        )

    # Summary of bootstrap conclusions
    selected_bootstrap = bootstrap.loc[
        bootstrap["city"].isin(selected_cities)
        & (bootstrap["horizon"] == horizon)
    ]

    counts = selected_bootstrap["conclusion"].value_counts()

    col1, col2, col3 = st.columns(3)

    col1.metric("Improvement", counts.get("Improvement", 0))
    col2.metric("Deterioration", counts.get("Deterioration", 0))
    col3.metric("Inconclusive", counts.get("Inconclusive", 0))

    st.caption(
        "Number of city-model comparisons by bootstrap conclusion. "
        "Exploratory results; no multiple-testing adjustment."
    )

    with st.expander("Bootstrap Confidence Intervals"):
        bootstrap_data = bootstrap.loc[
            bootstrap["city"].isin(selected_cities)
            & (bootstrap["horizon"] == horizon)
        ].copy()

        st.dataframe(
            bootstrap_data.round(3),
            hide_index=True,
            use_container_width=True,
        )

        st.caption(
            "Absolute MAE improvement and 95% confidence "
            "intervals in Kelvin, based on a paired 7-day "
            "block bootstrap. Results are exploratory."
        )

else:
    st.info("Select at least one city.")