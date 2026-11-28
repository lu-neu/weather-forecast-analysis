
import streamlit as st


st.title("Theory, Data Sources & Methodology")

st.subheader("How the Machine Learning Works")
st.markdown(
    "We do not predict weather from scratch. "
    "Instead, Ridge Regression and Gradient Boosting estimate errors "
    "in existing GFS temperature forecasts."
)

input_col, target_col, output_col = st.columns(
    [1.1, 1.2, 1.3], gap="large"
)

with input_col:
    st.markdown("**1. Input features**")
    st.markdown(r"**Feature vector:** $\mathbf{x}$")
    st.markdown(
        "- GFS forecast temperature\n"
        "- Forecast lead time (24/48/72 h)\n"
        "- Local hour of day\n"
        "- Calendar month"
    )
    st.caption(
        "Hour and month use sine/cosine encoding: six numerical features in total."
    )

with target_col:
    st.markdown("**2. Training target**")
    st.markdown(
        r"**Historical forecast error:** "
        r"$y = T_{\mathrm{GFS}} - T_{\mathrm{ERA5}}$"
    )
    st.markdown(
        "- $T_{\\mathrm{GFS}}$: GFS forecast temperature\n"
        "- $T_{\\mathrm{ERA5}}$: ERA5 reference temperature"
    )

with output_col:
    st.markdown("**3. Predict and correct**")
    st.markdown(r"**Predicted error:** $\hat{y} = f(\mathbf{x})$")
    st.markdown(
        r"**Corrected temperature:** "
        r"$\hat{T}_{\mathrm{corr}} = T_{\mathrm{GFS}} - \hat{y}$"
    )
    st.markdown(
        r"$f$: trained ML model  " "\n"
        r"$\hat{y}$: predicted GFS forecast error"
    )

st.caption(
    "Example: GFS forecasts 20.0 °C. ML predicts an error of +1.5 °C. "
    "The corrected forecast is 18.5 °C. Illustrative values only. "
    "ERA5 is used as a historical training and evaluation reference, "
    "not as an input feature."
)

st.markdown(
    """
    ## Data Sources

    - **Forecasts:** Open-Meteo Previous Runs API (GFS Global)
    - **Reference:** Open-Meteo Historical Archive (ERA5 reanalysis)
    - **Forecast horizons:** 24, 48, and 72 hours

    ## Analysis Periods

    **Historical error patterns · April 2024 – October 2026**

    - Descriptive analysis of forecast errors by local hour and calendar month.
    - Calendar months have unequal numbers of observations.

    **Machine-learning evaluation · May 4 – October 31, 2026**

    - Training and test data are separated chronologically.
    - Local and geographical transfer models are compared against
      the original, uncorrected GFS forecasts.

    ## Forecast Correction Methods

    We compare original GFS forecasts with three correction approaches:

    - Local bias correction
    - Ridge Regression
    - Gradient Boosting

    Local models are trained for individual cities. For the geographical
    transfer experiment, models trained in Mannheim are evaluated in
    other cities.

    ## Evaluation and Uncertainty

    The primary accuracy metric is **Mean Absolute Error (MAE)**.
    Model improvements are measured relative to uncorrected GFS
    forecasts, using ERA5 reanalysis as the reference.

    Uncertainty is assessed using **95% confidence intervals** from
    a paired **7-day block bootstrap**.

    ## Limitations

    - ERA5 is a model-based reanalysis, not an independent
      weather-station observation.
    - Repeated examination of the test period makes subsequent
      model comparisons exploratory.
    - Multiple comparisons have not been adjusted for.
    - Findings may not generalize to other periods or locations.
    """
)
