import sys
from pathlib import Path

import streamlit as st

project_root = Path(__file__).resolve().parent.parent

if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

st.set_page_config(
    page_title="Weather Forecast Performance Explorer",
    page_icon="🌤️",
    layout="wide",
)


# Sidebar navigation heading styling
st.html("""
<style>
    [data-testid="stNavSectionHeader"] {
        font-size: 16px !important;
        font-weight: 700 !important;
        color: var(--st-text-color, #262730) !important;
        margin-top: 8px !important;
        margin-bottom: 12px !important;
    }
</style>
""")


pages = [
    st.Page(
        "pages/overview.py",
        title="Overview",
        icon="🏠",
        default=True,
    ),
    st.Page(
        "pages/forecast_errors.py",
        title="Forecast Errors",
        icon="📊",
    ),
    st.Page(
        "pages/ml_performance.py",
        title="ML Performance",
        icon="🧠",
    ),
    st.Page(
        "pages/geographical_transfer.py",
        title="Geographical Transfer",
        icon="🌍",
    ),
    st.Page(
        "pages/methodology.py",
        title="Methodology & Data",
        icon="📘",
    ),
]

navigation = st.navigation({
    "🌤️ Weather Forecast Analysis": pages
})
navigation.run()

st.caption(
    "Weather data: [Open-Meteo](https://open-meteo.com/) "
    "([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)). "
    "GFS Global: NOAA/NCEP. "
    "ERA5 reanalysis: Copernicus Climate Change Service (C3S). "
    "Results are derived and aggregated."
)