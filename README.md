# Weather Forecast Error Analysis & Machine Learning

**An end-to-end Python data science project exploring
weather forecast accuracy, machine-learning corrections,
and geographical generalization.**

This project evaluates GFS Global temperature forecasts
across seven cities and three forecast horizons
(24, 48, and 72 hours). It combines statistical analysis,
machine learning, and an interactive Streamlit dashboard.

**Research question:** When can machine learning improve
numerical weather forecasts, and do these improvements
generalize across different climates and locations?

## Key Findings


- **Local corrections can substantially improve accuracy.**
  At the 24-hour horizon, locally trained Gradient Boosting
  achieved its largest MAE reduction in Madrid (57.2%)
  relative to the original GFS forecast.

- **Geographical transfer can fail dramatically.**
  At the 24-hour horizon, transferring a Mannheim-trained
  Gradient Boosting model to Singapore increased MAE
  by 79.2% relative to the original GFS forecast.

- **Shorter forecast horizons yield lower errors.**
  Across all seven cities, original GFS forecast errors
  decrease from 72 to 24 hours.

- **Forecast errors exhibit systematic patterns.**
  Biases and error magnitudes vary across locations,
  times of day, and seasons.

**Main takeaway:** Strong local model performance does
not guarantee successful geographical transfer.
Models should be evaluated in their intended deployment
environment rather than assumed to generalize.

All evaluations use ERA5 reanalysis as the reference.
The findings are exploratory: the historical test period
has been examined repeatedly, and multiple comparisons
have not been adjusted for.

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


## Reproducing the Historical Analysis

The Streamlit dashboard can be run directly using the
precomputed results in `app/data/`.

Reproducing the full historical analysis requires downloading
the underlying weather data, which are not included in the
repository.

### Historical data preparation

Historical GFS forecasts and ERA5 reference temperatures
are retrieved through Open-Meteo APIs.

For example, to prepare the Mannheim dataset:

```bash
python run_historical_backfill.py --city mannheim --end 2026-10
python run_merge_historical.py --city mannheim
```

The first script downloads monthly historical records.
The second combines all 31 monthly files into a single
city-level dataset and checks the expected record count.

Repeat this procedure for Berlin, Oslo, Madrid, Cairo,
Singapore, and Tokyo before running the full geographical
analysis.

### Analysis notebooks

The analysis is organized into three notebooks:

1. `01_statistical_analysis.ipynb` — Descriptive analysis
   of historical forecast errors in Mannheim.
2. `02_machine_learning.ipynb` — Local forecast correction,
   model selection, and evaluation in Mannheim.
3. `03_geographical_generalization.ipynb` — Cross-city
   transfer, local model comparisons, and uncertainty
   assessment.

The third notebook also generates the four aggregated
CSV files used by the dashboard.

### Reproducibility limitations

Historical datasets are excluded from Git because of
their size. Reproducing the analysis requires API access
and may depend on data availability.

The notebooks document the analysis steps, but the
complete workflow has not been independently verified
as a one-command reproduction from a clean environment.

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

