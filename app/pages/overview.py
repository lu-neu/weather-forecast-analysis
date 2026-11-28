import pandas as pd
import streamlit as st
from pathlib import Path
import altair as alt
from app.city_selector import city_selector

from src.locations import CITIES


# Page configuration

st.markdown(
    """
    <style>
        .block-container {
            padding-top: 1.5rem;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# Sidebar
st.sidebar.markdown("### 🌤️ Weather Forecast Analysis")
st.sidebar.caption("Select cities")

selected_cities = city_selector(CITIES, "city_")

# Main page
st.title("Weather Forecast Performance Explorer")

st.markdown(
    "How accurate are weather forecasts across different climates, "
    "and when does machine learning actually improve them?"
)

st.divider()

# Dashboard KPIs: global project findings
kpi_cols = st.columns(4, gap="small")

kpis = [
    ("Locations analyzed", "7", "Cities across different climates"),
    ("Evaluation period", "May–Oct", "2026 · Historical test data"),
    ("Best local improvement · 24 h", "57.2%", "Madrid · Locally trained Boosting",),
    ("Largest transfer deterioration · 24 h", "79.2%", "Singapore · Mannheim-trained Boosting",),
]

st.caption(
    "All MAE improvements are relative to the original GFS forecasts. "
    "Forecast accuracy is evaluated against ERA5 reanalysis."
)

for column, (label, value, description) in zip(kpi_cols, kpis):
    with column:
        with st.container(border=True):
            if "Best local improvement" in label:
                st.caption(label)
                st.markdown(f"### :green[↓ {value}]")

            elif "Largest transfer deterioration" in label:
                st.caption(label)
                st.markdown(f"### :red[↑ {value}]")

            else:
                st.metric(label, value)

            st.caption(description)

# World map
# Prepare map data
map_data = pd.DataFrame(
    [
        {"lat": latitude, "lon": longitude}
        for city, (latitude, longitude, timezone) in CITIES.items()
        if city in selected_cities
    ]
)

# Load historical data for the test period
@st.cache_data
def load_model_comparison():
    file_path = (
        Path(__file__).resolve().parents[1]
        / "data"
        / "model_comparison.csv"
    )

    return pd.read_csv(file_path)

@st.cache_data
def load_transfer_bootstrap():
    file_path = (
        Path(__file__).resolve().parents[1]
        / "data"
        / "transfer_bootstrap.csv"
    )

    return pd.read_csv(file_path)

# Load precomputed GFS MAE values
comparison = load_model_comparison()

results = []

for row in comparison.itertuples(index=False):
    if row.city in selected_cities:
        results.append(
            {
                "City": row.city.title(),
                "Horizon": f"{row.horizon} h",
                "GFS MAE (K)": row.GFS,
            }
        )

# Dashboard layout
map_col, findings_col = st.columns([1, 1.2], gap="large")
chart_col, transfer_col = st.columns([1, 1.2], gap="large")

with findings_col:
    st.subheader("Research Insights")

    insights = [
        (
            "🌡️ GFS overestimates temperatures in 6 of 7 cities",
            "At the 24-hour horizon, GFS is systematically "
            "warmer than ERA5 on average in all evaluated "
            "cities except Oslo, where it is colder.",
        ),
        (
            "🕒 Forecast accuracy improves as the event approaches",
            "Across all seven cities, average GFS errors decrease "
            "as the lead time shortens from 72 to 24 hours.",
        ),
        (
            "🧠 Locally trained ML improves forecasts in all seven cities",
            "Both Ridge Regression and Gradient Boosting reduce "
            "the 24-hour GFS forecast error across all evaluated "
            "locations, although improvements vary in magnitude.",
        ),
    ]

    for title, description in insights:
        with st.container(border=True):
            st.markdown(f"**{title}**")
            st.caption(description)

if results:
    results_df = pd.DataFrame(results)

    with map_col:
        st.subheader("Analysis Locations")
        st.map(map_data, height=280)

    with chart_col:
        st.subheader("Forecast Accuracy by City")

        gfs_tab, ml_tab = st.tabs([
        "GFS · Horizons",
        "ML · Local Models",
    ])

        with gfs_tab:
            horizon_order = ["72 h", "48 h", "24 h"]

            chart = (
                alt.Chart(results_df)
                .mark_bar()
                .encode(
                    x=alt.X(
                        "GFS MAE (K):Q",
                        title="GFS MAE (K)",
                    ),
                    y=alt.Y(
                        "City:N",
                        sort=[
                            city.title()
                            for city in selected_cities
                        ],
                        title=None,
                    ),
                    yOffset=alt.YOffset(
                        "Horizon:N",
                        sort=horizon_order,
                    ),
                    color=alt.Color(
                        "Horizon:N",
                        sort=horizon_order,
                        scale=alt.Scale(
                            domain=horizon_order,
                            range=[
                                "#C9545A",  # 72 h: red
                                "#E3AA57",  # 48 h: orange
                                "#21836A",  # 24 h: green
                            ],
                        ),
                        legend=alt.Legend(
                            title=None,
                            orient="bottom",
                        ),
                    ),
                    tooltip=[
                        "City:N",
                        "Horizon:N",
                        alt.Tooltip(
                            "GFS MAE (K):Q",
                            format=".3f",
                        ),
                    ],
                )
                .properties(height=290)
            )

            st.altair_chart(
                chart,
                use_container_width=True,
            )

        with ml_tab:
            comparison = load_model_comparison()
            ml_horizon = st.radio(
                "Forecast horizon",
                options=[24, 48, 72],
                format_func=lambda h: f"{h} h",
                horizontal=True,
                key="ml_horizon",
            )

            model_columns = [
                "GFS",
                "Local bias",
                "Ridge local",
                "Gradient Boosting local",
            ]

            ml_data = comparison.loc[
                (comparison["city"].isin(selected_cities))
                & (comparison["horizon"] == ml_horizon),
                ["city"] + model_columns,
            ]

            ml_data = (
                ml_data.set_index("city")
                .reindex(selected_cities)
            )

            ml_data.index = ml_data.index.str.title()

            st.bar_chart(
                ml_data,
                horizontal=True,
                stack=False,
                sort=False,
                height=290,
            )

    with st.expander("Detailed model comparison (MAE)"):
        detail_horizon = st.selectbox(
            "Forecast horizon",
            options=[24, 48, 72],
            format_func=lambda h: f"{h} h",
            key="detail_horizon",
        )

        comparison = load_model_comparison()

        detail_columns = [
            "city",
            "GFS",
            "Local bias",
            "Ridge local",
            "Gradient Boosting local",
            "Ridge transfer",
            "Gradient Boosting transfer",
        ]

        detail_data = comparison.loc[
            comparison["city"].isin(selected_cities)
            & (comparison["horizon"] == detail_horizon),
            detail_columns,
        ].copy()

        detail_data["city"] = detail_data["city"].str.title()

        st.dataframe(
            detail_data,
            hide_index=True,
            use_container_width=True,
        )

        st.caption(
            "Mean Absolute Error (MAE) in Kelvin. "
            "Lower values indicate better accuracy."
        )

else:
    st.info("Select at least one city to compare forecast errors.")

# Geographical transfer heatmap
transfer_col.subheader("Geographical Model Transfer")

transfer_col.caption(
    "Mannheim-trained models evaluated across different cities. "
    "Positive values indicate an MAE reduction compared with GFS."
)

transfer_horizon = transfer_col.radio(
    "Forecast horizon",
    options=[72, 48, 24],
    format_func=lambda h: f"{h} h",
    horizontal=True,
    key="transfer_horizon",
)

if selected_cities:
    comparison = load_model_comparison()

    transfer = comparison.loc[
        (comparison["city"].isin(selected_cities))
        & (comparison["horizon"] == transfer_horizon),
        [
            "city",
            "GFS",
            "Ridge transfer",
            "Gradient Boosting transfer",
        ],
    ].copy()

    # Percentage improvement relative to GFS
    for model in ["Ridge transfer", "Gradient Boosting transfer"]:
        transfer[model] = (
            (transfer["GFS"] - transfer[model])
            / transfer["GFS"]
            * 100
        )

    heatmap = (
        transfer.set_index("city")[
            ["Ridge transfer", "Gradient Boosting transfer"]
        ]
        .reindex(selected_cities)
    )

    heatmap.index = heatmap.index.str.title()
    heatmap.index.name = "City"

    # Symmetric color scale centered at zero
    color_limit = max(heatmap.abs().max().max(), 1)

    styled_heatmap = (
        heatmap.style
        .background_gradient(
            cmap="RdYlGn",
            vmin=-color_limit,
            vmax=color_limit,
        )
        .format("{:+.1f}%")
    )

    transfer_col.dataframe(
        styled_heatmap,
        use_container_width=True,
    )

    with transfer_col.expander("Bootstrap confidence intervals"):
        bootstrap = load_transfer_bootstrap()

        bootstrap_data = bootstrap.loc[
            bootstrap["city"].isin(selected_cities)
            & (bootstrap["horizon"] == transfer_horizon),
            [
                "city",
                "model",
                "MAE improvement",
                "CI lower",
                "CI upper",
                "conclusion",
            ],
        ]

        st.dataframe(
            bootstrap_data,
            hide_index=True,
            use_container_width=True,
        )

        st.caption(
            "Absolute MAE improvements and 95% confidence "
            "intervals in Kelvin, estimated using a paired "
            "7-day block bootstrap. Exploratory comparisons."
        )

else:
    transfer_col.info(
        "Select at least one city to display transfer results."
    )

# Data sources and methodological limitations
with st.expander("Data Sources & Methodology"):
    st.markdown(
        """
        **Data sources**
        - Forecasts: Open-Meteo Previous Runs API (GFS Global).
        - Reference: Open-Meteo Historical Archive (ERA5 reanalysis).
        - Historical period: April 2024 – October 2026.
        - Evaluation period: May 4 – October 31, 2026.

        **Model evaluation**
        - Forecast horizons: 24, 48, and 72 hours.
        - Performance metric: Mean Absolute Error (MAE).
        - Local models are trained on data from their respective cities.
        - Transfer models are trained in Mannheim and evaluated
          across different locations.

        **Statistical uncertainty**
        - 95% confidence intervals are estimated using a paired
          7-day block bootstrap.
        - The comparisons are exploratory and are not adjusted
          for multiple testing.

        **Limitations**
        - ERA5 is a model-based reanalysis, not an independent
          weather-station observation.
        - Results may not generalize to other periods or locations.
        - Repeated examination of the test period limits the
          interpretation as a strictly untouched final evaluation.
        """
    )