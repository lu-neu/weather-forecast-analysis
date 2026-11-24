# Weather Forecast Analytics

End-to-end data science project investigating the accuracy of short-term temperature forecasts and the potential for machine learning-based forecast corrections.

## Data Validation (M1)

**Dataset:** `weather_data_snapshot_2026-10-16.csv`

**Location:** Mannheim, Germany

**Source:** Open-Meteo APIs

### Validation Results

| Check | Result |
|---|---|
| Total records | 4,083 |
| Complete records | 3,997 |
| Invalid timestamps | 0 |
| Duplicate timestamps | 0 |
| Missing historical timestamps | 0 |
| Missing reference temperatures | 3 |
| Temperature plausibility | No suspicious values detected |

Missing historical forecast values are concentrated in January 2024. The final three records without reference temperatures represent future forecast targets relative to the snapshot.

### Methodological Considerations

- Historical reference temperatures originate from model-based reanalysis data rather than independent weather station measurements.
- Historical API data and operationally collected forecasts require careful comparison.
- The original data collection scripts do not consistently preserve data provenance.
- Forecast horizons and timezone handling require further verification before machine learning.

### Next Steps

- M2: Code refactoring and modularization
- M3: Exploratory data analysis
- M4: Machine learning
- M5–M6: Multi-location analysis and model comparison
- M7: Interactive Streamlit dashboard
- M8: Documentation and deployment