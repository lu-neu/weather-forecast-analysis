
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

    Rather than predicting temperature directly, we estimate
    systematic GFS forecast errors and subtract the predicted
    errors from the original forecasts.

    We compare three correction approaches:

    - **Local bias correction:** A horizon-specific mean error
      estimated from historical training data. This provides
      a simple and interpretable benchmark.
    - **Ridge Regression:** A regularized linear model that
      captures systematic relationships while limiting model
      complexity. Input features are standardized.
    - **Gradient Boosting:** A nonlinear model that can capture
      more complex relationships and feature interactions.

    **Training and model selection**

    The data are split chronologically into training
    (April 2024–December 2025), validation
    (January 4–April 30, 2026), and test
    (May 4–October 31, 2026), with three-day gaps.

    Ridge Regression uses a fixed regularization parameter
    (alpha = 1.0). Five Gradient Boosting configurations
    are compared using Mannheim validation MAE across all
    three forecast horizons.

    The selected Boosting configuration is reused for local
    models in other cities without separate hyperparameter
    tuning. Final models are fitted on training and validation
    data before test evaluation.

    For geographical transfer, Mannheim-trained models are
    evaluated in other cities without retraining or calibration.

    ## Evaluation and Uncertainty

    The primary accuracy metric is **Mean Absolute Error (MAE)**,
    measured in Kelvin against ERA5 reanalysis.

    Relative improvement is calculated as the percentage
    reduction in MAE compared with uncorrected GFS forecasts.
    Negative values indicate a deterioration in accuracy.

    **Why block bootstrap?**

    Hourly forecast errors are temporally dependent because
    weather conditions persist over time. Resampling individual
    observations would ignore this dependence.

    We therefore use a paired moving block bootstrap with
    168 consecutive hourly observations per block and
    1,000 resamples.

    Pairing preserves the comparison between model errors
    at the same forecast targets. Block resampling partially
    accounts for temporal dependence.

    We report percentile-based 95% confidence intervals for
    MAE differences. An interval entirely above zero suggests
    an improvement under the chosen bootstrap assumptions.

    The seven-day block length is a pragmatic choice.
    A sensitivity analysis using 1-, 7-, and 14-day blocks
    supports the descriptive horizon comparison in Notebook 01,
    but does not establish robustness for every ML comparison.

    Results are exploratory: confidence intervals are not
    adjusted for multiple comparisons, and the test period
    has been examined repeatedly.

    ## Limitations

    - ERA5 is a model-based reanalysis, not an independent
      weather-station observation.
    - Repeated examination of the test period makes subsequent
      model comparisons exploratory.
    - Multiple comparisons have not been adjusted for.
    - Findings may not generalize to other periods or locations.
    """
)
