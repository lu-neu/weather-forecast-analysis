# Weather Forecast Error Analysis & Machine Learning

**An end-to-end Python data science project investigating temperature forecast accuracy, machine-learning corrections, and geographical generalization.**

This project evaluates GFS Global temperature forecasts across seven cities and three forecast horizons (24, 48, and 72 hours). It combines historical weather data analysis, statistical evaluation, machine learning, and an interactive Streamlit dashboard.

The central research question is:

**When can machine-learning models improve numerical weather forecasts, and how well do these improvements transfer to other locations?**

## Key Findings

- **Local ML corrections can substantially improve forecast accuracy.** The largest observed improvement was a **57.2% reduction in MAE** for locally trained Gradient Boosting in Madrid at the 24-hour horizon.
- **Geographical generalization is not guaranteed.** Transferring a Mannheim-trained Gradient Boosting model to Singapore increased the 24-hour MAE by **79.2%** relative to the original GFS forecast.
- **Forecast accuracy improves as the forecast event approaches.** Across all seven cities, original GFS forecast errors decrease from the 72-hour to the 24-hour horizon.
- **Forecast errors vary by location, time of day, and season.** The project explores systematic temperature biases and temporal error patterns.

All error measurements use ERA5 reanalysis as the reference. The machine-learning results are based on a held-out historical evaluation period and should be interpreted in light of the project's methodological limitations.

## Interactive Dashboard

A five-page Streamlit application presents the main results:

1. **Overview** — Key findings, performance indicators, and a map of the seven locations.
2. **Forecast Errors** — Bias, MAE, RMSE, time-of-day patterns, and seasonal variation.
3. **ML Performance** — Local bias correction, Ridge Regression, and Gradient Boosting compared with original GFS forecasts.
4. **Geographical Transfer** — Performance of Mannheim-trained models across other cities, including bootstrap confidence intervals.
5. **Methodology & Data** — Data sources, evaluation methodology, and limitations.

![Weather Forecast Performance Explorer — Overview](docs/images/overview.png)

*Interactive Streamlit dashboard showing forecast accuracy,
machine-learning improvements, and geographical transfer results.*

**Live dashboard:** [Explore the interactive dashboard](https://weather-forecast-explorer-luneu.streamlit.app/)

## Data and Methodology

**Data sources**
- GFS Global forecasts: Open-Meteo Previous Runs API
- Reference temperatures: Open-Meteo Historical Archive / ERA5 reanalysis

**Study design**
- Locations: Mannheim, Berlin, Oslo, Madrid, Cairo, Singapore, and Tokyo
- Forecast horizons: 24, 48, and 72 hours
- Historical data: April 2024 – October 2026
- ML evaluation period: May 4 – October 31, 2026
- Models: Local bias correction, Ridge Regression, and Gradient Boosting
- Evaluation: MAE, bias, RMSE, and paired block-bootstrap confidence intervals

## Technology

**Python 3.11 · pandas · NumPy · scikit-learn · Streamlit · Altair · Jupyter · Git**

The project separates data processing, analysis, testing, and presentation. The dashboard loads four precomputed CSV files and does not require the complete historical dataset to run.

## Running the Dashboard Locally

From the project root:

1. Create and activate a Python virtual environment.
2. Install dependencies with `pip install -r requirements.txt`.
3. Start the dashboard with `streamlit run app/main.py`.

Run the automated tests with:

`python -m unittest discover -s tests -v`

**Note:** Reproducing the complete historical analysis requires datasets that are not included in the repository. The precomputed dashboard results are included under `app/data/`.

## Data Attribution and Licensing

Forecast and reference data were accessed through
[Open-Meteo](https://open-meteo.com/).

- **Forecast model:** GFS Global (NOAA/NCEP)
- **Reference dataset:** ERA5 reanalysis,
  Copernicus Climate Change Service (C3S)
- **Open-Meteo data licence:**
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

The included dashboard CSV files contain derived and aggregated
evaluation metrics rather than the full historical weather data.

Contains modified Copernicus Climate Change Service information
(2024–2026). Neither the European Commission nor ECMWF is
responsible for any use that may be made of the Copernicus
information or data it contains.

[Weather data by Open-Meteo.com](https://open-meteo.com/)

## Limitations

- ERA5 is a model-based reanalysis rather than an independent weather-station observation dataset.
- Repeated examination of the test period means that subsequent model comparisons should be considered exploratory.
- Multiple comparisons have not been adjusted for.
- Results may not generalize to other periods, forecasting systems, or locations.

