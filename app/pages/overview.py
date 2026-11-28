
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

# Research Insights zuerst
st.sidebar.markdown("**Research Insights**")

st.sidebar.markdown(
    "🌡️ **Warm bias · 6/7 cities**  \n"
    "GFS is warmer than ERA5 at 24 h, except Oslo."
)

st.sidebar.markdown(
    "🕒 **Shorter horizon, lower error**  \n"
    "GFS errors decrease from 72 h to 24 h in all cities."
)

st.sidebar.markdown(
    "🧠 **Local ML · 7/7 cities**  \n"
    "Ridge and Boosting both improve 24 h forecast accuracy."
)

# Städte-Auswahl ganz nach unten
st.sidebar.divider()
st.sidebar.markdown("**Select cities**")

selected_cities = city_selector(CITIES, "city_")

# Main page
st.title("Weather Forecast Performance Explorer")

st.markdown(
    "How accurate are weather forecasts across different climates, "
    "and when does machine learning actually improve them?"
)

# Prepare selected city coordinates for the world map
map_data = pd.DataFrame(
    [
        {
            "city": city,
            "lat": latitude,
            "lon": longitude,
        }
        for city, (latitude, longitude, timezone) in CITIES.items()
        if city in selected_cities
    ],
    columns=["city", "lat", "lon"],
)

# Load aggregated historical test-period results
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

# Upper dashboard: three KPIs and chronological split on the left, map on the right.
summary_col, map_col = st.columns([1.8, 1.2], gap="large")

with summary_col:
    # Dashboard KPIs: global project findings
    kpi_cols = st.columns(3, gap="small")

    kpis = [
        ("Test period", "May–Oct", "2026 · Historical test data"),
        ("Best local improvement · 24 h", "57.2%", "Madrid · Locally trained Boosting",),
        ("Largest transfer deterioration · 24 h", "79.2%", "Singapore · Mannheim-trained Boosting",),
    ]

    for column, (label, value, description) in zip(kpi_cols, kpis):
        with column:
            with st.container(border=True, height=210):
                if "Best local improvement" in label:
                    st.caption(label)
                    st.markdown(f"### :green[↓ {value}]")

                elif "Largest transfer deterioration" in label:
                    st.caption(label)
                    st.markdown(f"### :red[↑ {value}]")

                else:
                    st.metric(label, value)

                st.caption(description)

    st.caption(
        "All MAE improvements are relative to the original GFS forecasts. "
        "Forecast accuracy is evaluated against ERA5 reanalysis."
    )

    st.markdown("#### Chronological Data Split")

    split_data = pd.DataFrame([
        {
            "Stage": "Training",
            "Start": "2024-04-01",
            "End": "2026-01-01",
        },
        {
            "Stage": "Validation",
            "Start": "2026-01-04",
            "End": "2026-05-01",
        },
        {
            "Stage": "Test",
            "Start": "2026-05-04",
            "End": "2026-11-01",
        },
    ])

    # Place all three periods on the same horizontal row.
    split_data["Row"] = "Data split"

    # Calculate the center of each period for its label.
    start = pd.to_datetime(split_data["Start"])
    end = pd.to_datetime(split_data["End"])

    split_data["Midpoint"] = start + (end - start) / 2

    bars = (
        alt.Chart(split_data)
        .mark_bar(size=36)
        .encode(
            x=alt.X("Start:T", title=None),
            x2="End:T",
            y=alt.Y("Row:N", axis=None),
            color=alt.Color(
                "Stage:N",
                scale=alt.Scale(
                    domain=["Training", "Validation", "Test"],
                    range=["#476D9B", "#E3AA57", "#21836A"],
                ),
                legend=None,
            ),
            tooltip=[
                "Stage:N",
                alt.Tooltip("Start:T", format="%d %b %Y"),
                alt.Tooltip("End:T", format="%d %b %Y"),
            ],
        )
    )

    labels = (
        alt.Chart(split_data)
        .mark_text(fontSize=13, fontWeight="bold")
        .encode(
            x="Midpoint:T",
            y=alt.Y("Row:N", axis=None),
            text="Stage:N",
            color=alt.condition(
                alt.datum.Stage == "Validation",
                alt.value("#202020"),
                alt.value("#FFFFFF"),
            ),
        )
    )

    chart = (bars + labels).properties(height=80)

    st.altair_chart(chart, use_container_width=True)

    st.caption(
        "Three-day gaps separate training, validation and test. "
        "After model selection, final models are fitted on "
        "training + validation data. The test period "
        "(May–October 2026) is excluded from training."
    )

with map_col:

    world = (
        alt.Chart(
            alt.topo_feature(
                "https://cdn.jsdelivr.net/npm/vega-datasets@3/data/world-110m.json",
                "countries",
            )
        )
        .mark_geoshape(
            fill="#E6EAED",
            stroke="#FFFFFF",
            strokeWidth=0.4,
        )
    )

    cities = (
        alt.Chart(map_data)
        .mark_circle(size=85, color="#C9545A")
        .encode(
            longitude="lon:Q",
            latitude="lat:Q",
            tooltip=[alt.Tooltip("city:N", title="City")],
        )
    )

    world_map = (
        alt.layer(world, cities)
        .project(type="equalEarth")
        .properties(height=230)
    )

    st.altair_chart(world_map, use_container_width=True)
    st.caption(
        f"Analysis locations · {len(selected_cities)} of {len(CITIES)} cities selected"
    )

# Lower dashboard: two equally visible result panels.
# Reuse the upper columns to avoid unused vertical space.
chart_col = summary_col
transfer_col = map_col

with chart_col:
    st.subheader("Forecast Accuracy by City")
    if results:
        results_df = pd.DataFrame(results)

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
                        axis=alt.Axis(
                            labelOverlap=False,
                        ),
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
                .properties(height=230)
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

# Detailed model comparison follows both panels (collapsed by default).
if results:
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
