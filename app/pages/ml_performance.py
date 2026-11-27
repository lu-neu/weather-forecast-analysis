from pathlib import Path
import altair as alt
import pandas as pd
import streamlit as st
from app.city_selector import city_selector


@st.cache_data
def load_model_comparison():
    file_path = (
        Path(__file__).resolve().parents[1]
        / "data"
        / "model_comparison.csv"
    )
    return pd.read_csv(file_path)


data = load_model_comparison()

st.title("Local Machine Learning Performance")

st.markdown(
    "How much can locally trained machine-learning models "
    "improve GFS temperature forecasts across different cities?"
)

# City selection
st.sidebar.subheader("ML Performance Settings")
st.sidebar.caption("Select cities")

selected_cities = city_selector(data["city"].unique(), "ml_city_")

# Analysis settings
horizon = st.radio(
    "Forecast horizon",
    options=[72, 48, 24],
    format_func=lambda h: f"{h} h",
    horizontal=True,
)

# Models evaluated for each city
model_columns = [
    "GFS",
    "Local bias",
    "Ridge local",
    "Gradient Boosting local",
]

# Consistent model colors
model_colors = {
    "GFS": "#476D9B",
    "Local bias": "#60A5D9",
    "Ridge local": "#E69B48",
    "Gradient Boosting local": "#8A6BC1",
}

# Filter results
filtered = data.loc[
    data["city"].isin(selected_cities)
    & (data["horizon"] == horizon),
    ["city"] + model_columns,
].copy()

if not filtered.empty:
    filtered = filtered.set_index("city")
    filtered = filtered.reindex(selected_cities)
    filtered.index = filtered.index.str.title()
    filtered.index.name = "City"

    city_order = filtered.index.tolist()

    # Prepare absolute MAE values
    mae_data = (
        filtered.reset_index()
        .melt(
            id_vars="City",
            value_vars=model_columns,
            var_name="Model",
            value_name="MAE",
        )
    )

    # Calculate relative improvements over GFS
    improvements = pd.DataFrame(index=filtered.index)

    for model in model_columns[1:]:
        improvements[model] = (
            (filtered["GFS"] - filtered[model])
            / filtered["GFS"]
            * 100
        )

    improvements.index.name = "City"

    improvement_data = (
        improvements.reset_index()
        .melt(
            id_vars="City",
            var_name="Model",
            value_name="Improvement",
        )
    )

    improvement_data["Result"] = improvement_data[
        "Improvement"
    ].apply(
        lambda value: (
            "Improvement" if value >= 0
            else "Deterioration"
        )
    )

    # Create two dashboard columns
    left_col, right_col = st.columns(2, gap="large")

    with left_col:
        st.subheader("Absolute Forecast Error")
        st.caption("MAE in Kelvin · Lower is better")

        mae_chart = (
            alt.Chart(mae_data)
            .mark_bar()
            .encode(
                x=alt.X(
                    "MAE:Q",
                    title="MAE (K)",
                    scale=alt.Scale(zero=True),
                ),
                y=alt.Y(
                    "City:N",
                    sort=city_order,
                    title=None,
                ),
                yOffset=alt.YOffset(
                    "Model:N",
                    sort=model_columns,
                ),
                color=alt.Color(
                    "Model:N",
                    sort=model_columns,
                    scale=alt.Scale(
                        domain=model_columns,
                        range=[
                            model_colors[model]
                            for model in model_columns
                        ],
                    ),
                    legend=alt.Legend(
                        title=None,
                        orient="bottom",
                    ),
                ),
                tooltip=[
                    "City:N",
                    "Model:N",
                    alt.Tooltip("MAE:Q", format=".3f"),
                ],
            )
            .properties(height=380)
        )

        st.altair_chart(
            mae_chart,
            use_container_width=True,
        )

    with right_col:
        st.subheader("Improvement vs. GFS")
        st.caption("MAE reduction in % · Higher is better")

        # Symmetric scale around zero
        limit = max(
            10,
            improvement_data["Improvement"].abs().max() * 1.1,
        )

        improvement_chart = (
            alt.Chart(improvement_data)
            .mark_bar()
            .encode(
                x=alt.X(
                    "Improvement:Q",
                    title="MAE improvement (%)",
                    scale=alt.Scale(
                        domain=[-limit, limit],
                    ),
                ),
                y=alt.Y(
                    "City:N",
                    sort=city_order,
                    title=None,
                ),
                yOffset=alt.YOffset(
                    "Model:N",
                    sort=model_columns[1:],
                ),
                color=alt.Color(
                    "Model:N",
                    sort=model_columns[1:],
                    scale=alt.Scale(
                        domain=model_columns[1:],
                        range=[
                            model_colors[model]
                            for model in model_columns[1:]
                        ],
                    ),
                    legend=alt.Legend(
                        title=None,
                        orient="bottom",
                    ),
                ),
                tooltip=[
                    "City:N",
                    "Model:N",
                    alt.Tooltip(
                        "Improvement:Q",
                        title="Improvement (%)",
                        format="+.1f",
                    ),
                ],
            )
            .properties(height=380)
        )

        # Highlight zero: improvement vs. deterioration
        zero_line = (
            alt.Chart(pd.DataFrame({"zero": [0]}))
            .mark_rule(
                color="#555555",
                strokeWidth=1.5,
            )
            .encode(x="zero:Q")
        )

        st.altair_chart(
            improvement_chart + zero_line,
            use_container_width=True,
        )

    st.caption(
        "Model colors are consistent across both charts. "
        "Positive MAE improvement means better accuracy than GFS; "
        "negative values mean worse accuracy. "
        "Results are exploratory."
    )

    # Detailed numerical results
    with st.expander("Detailed model results"):
        st.markdown("**Absolute MAE (K)**")
        st.dataframe(
            filtered.round(3),
            use_container_width=True,
        )

        st.markdown("**Improvement vs. GFS (%)**")
        st.dataframe(
            improvements.style.format("{:+.1f}%"),
            use_container_width=True,
        )

else:
    st.info("Select at least one city to compare models.")