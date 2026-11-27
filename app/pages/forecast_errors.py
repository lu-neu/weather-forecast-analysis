from pathlib import Path
import altair as alt
import pandas as pd
import streamlit as st
from app.city_selector import city_selector


@st.cache_data
def load_error_metrics():
    file_path = (
        Path(__file__).resolve().parents[1]
        / "data"
        / "forecast_error_metrics.csv"
    )

    return pd.read_csv(file_path)

@st.cache_data
def load_temporal_metrics():
    file_path = (
        Path(__file__).resolve().parents[1]
        / "data"
        / "temporal_error_metrics.csv"
    )
    return pd.read_csv(file_path)

temporal_data = load_temporal_metrics()

data = load_error_metrics()

st.title("Forecast Error Analysis")

st.markdown(
    "Explore systematic temperature biases and forecast "
    "accuracy across different cities and forecast horizons."
)

# Sidebar city selection
st.sidebar.subheader("Forecast Error Settings")
st.sidebar.caption("Select cities")

selected_cities = city_selector(data["city"].unique(), "error_city_")

# Analysis controls
horizon_mode = st.radio(
    "Forecast horizon display",
    options=["Compare all horizons", "Single horizon"],
    horizontal=True,
)

horizon = None

if horizon_mode == "Single horizon":
    horizon = st.radio(
        "Forecast horizon",
        options=[72, 48, 24],
        format_func=lambda h: f"{h} h",
        horizontal=True,
    )

metric_labels = {
    "bias": "Bias (K)",
    "MAE": "Mean Absolute Error (K)",
    "RMSE": "Root Mean Squared Error (K)",
}

city_tab, hourly_tab, seasonal_tab = st.tabs([
    "City Comparison",
    "Time of Day",
    "Seasonality",
])

selected_metric = city_tab.radio(
    "Error metric",
    options=list(metric_labels),
    format_func=lambda metric: metric_labels[metric],
    horizontal=True,
)

# Filter data
filtered = data.loc[
    data["city"].isin(selected_cities)
].copy()

if horizon is not None:
    filtered = filtered.loc[
        filtered["horizon"] == horizon
    ]

if not filtered.empty:
    filtered["city"] = filtered["city"].str.title()

    city_tab.subheader(metric_labels[selected_metric])

    if horizon is None:
        horizon_order = ["72 h", "48 h", "24 h"]

        chart_data = filtered[
            ["city", "horizon", selected_metric]
        ].copy()

        chart_data["horizon"] = (
            chart_data["horizon"].astype(str) + " h"
        )

        chart = (
            alt.Chart(chart_data)
            .mark_bar()
            .encode(
                x=alt.X(
                    f"{selected_metric}:Q",
                    title=metric_labels[selected_metric],
                ),
                y=alt.Y(
                    "city:N",
                    sort=[city.title() for city in selected_cities],
                    title=None,
                ),
                yOffset=alt.YOffset(
                    "horizon:N",
                    sort=horizon_order,
                ),
                color=alt.Color(
                    "horizon:N",
                    sort=horizon_order,
                    scale=alt.Scale(
                        domain=horizon_order,
                        range=["#C9545A", "#E3AA57", "#21836A"],
                    ),
                    legend=alt.Legend(
                        title=None,
                        orient="bottom",
                    ),
                ),
                tooltip=[
                    "city:N",
                    "horizon:N",
                    alt.Tooltip(
                        f"{selected_metric}:Q",
                        format=".3f",
                    ),
                ],
            )
            .properties(height=380)
        )

        city_tab.altair_chart(chart, use_container_width=True)

    else:
        # Compare cities for a single horizon
        city_tab.bar_chart(
            filtered,
            x="city",
            y=selected_metric,
            horizontal=True,
            sort=False,
            height=350,
        )

    if selected_metric == "bias":
        city_tab.caption(
            "Positive bias: GFS overestimates temperature. "
            "Negative bias: GFS underestimates temperature."
        )

    with city_tab.expander("Detailed error metrics"):
        st.dataframe(
            filtered[
                ["city", "horizon", "count", "bias", "MAE", "RMSE"]
            ].round(3),
            hide_index=True,
            use_container_width=True,
        )

else:
    city_tab.info("Select at least one city to display results.")

def show_temporal_pattern(tab, dimension):
    with tab:
        if not selected_cities:
            st.info("Select at least one city.")
            return

        city = st.selectbox(
            "City",
            options=selected_cities,
            format_func=str.title,
            key=f"{dimension}_city",
        )

        metric = st.radio(
            "Error metric",
            options=["MAE", "bias"],
            format_func=lambda m: {
                "MAE": "MAE (K)",
                "bias": "Bias (K)",
            }[m],
            horizontal=True,
            key=f"{dimension}_metric",
        )

        subset = temporal_data.loc[
            (temporal_data["city"] == city)
            & (temporal_data["dimension"] == dimension)
        ].copy()

        if horizon is not None:
            subset = subset.loc[
                subset["horizon"] == horizon
            ]

        subset["Horizon"] = (
            subset["horizon"].astype(str) + " h"
        )

        horizon_order = ["72 h", "48 h", "24 h"]

        if dimension == "hour":
            x_encoding = alt.X(
                "value:Q",
                title="Local hour of day",
                scale=alt.Scale(domain=[0, 23]),
            )
        else:
            months = [
                "Jan", "Feb", "Mar", "Apr",
                "May", "Jun", "Jul", "Aug",
                "Sep", "Oct", "Nov", "Dec",
            ]

            subset["Month"] = subset["value"].apply(
                lambda m: months[int(m) - 1]
            )

            x_encoding = alt.X(
                "Month:N",
                sort=months,
                title="Calendar month",
            )

        chart = (
            alt.Chart(subset)
            .mark_line(point=True, strokeWidth=2.5)
            .encode(
                x=x_encoding,
                y=alt.Y(
                    f"{metric}:Q",
                    title=f"{metric} (K)",
                ),
                color=alt.Color(
                    "Horizon:N",
                    sort=horizon_order,
                    scale=alt.Scale(
                        domain=horizon_order,
                        range=[
                            "#C9545A",  # 72 h
                            "#E3AA57",  # 48 h
                            "#21836A",  # 24 h
                        ],
                    ),
                    legend=alt.Legend(
                        title=None,
                        orient="bottom",
                    ),
                ),
                tooltip=[
                    alt.Tooltip("Horizon:N"),
                    alt.Tooltip(
                        f"{metric}:Q",
                        format=".3f",
                    ),
                ],
            )
            .properties(height=350)
        )

        st.altair_chart(
            chart,
            use_container_width=True,
        )

        st.caption(
            "Descriptive GFS error patterns from April 2024 "
            "to October 2026, aggregated by local time. "
            "These results use the full historical dataset."
        )


show_temporal_pattern(hourly_tab, "hour")
show_temporal_pattern(seasonal_tab, "month")