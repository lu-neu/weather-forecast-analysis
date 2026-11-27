import streamlit as st


st.title("Methodology & Data")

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