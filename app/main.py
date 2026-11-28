import streamlit as st

st.set_page_config(
    page_title="Weather Forecast Performance Explorer",
    page_icon="🌤️",
    layout="wide",
)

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

navigation = st.navigation(pages)
navigation.run()