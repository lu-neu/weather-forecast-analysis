import streamlit as st


def city_selector(cities, key_prefix):
    cities = list(cities)

    def set_all(selected):
        for city in cities:
            st.session_state[f"{key_prefix}{city}"] = selected

    # Select / deselect all buttons
    select_col, deselect_col = st.sidebar.columns(2)

    with select_col:
        st.button(
            "Select all",
            on_click=set_all,
            args=(True,),
            key=f"{key_prefix}select_all",
            use_container_width=True,
        )

    with deselect_col:
        st.button(
            "Deselect all",
            on_click=set_all,
            args=(False,),
            key=f"{key_prefix}deselect_all",
            use_container_width=True,
        )

    # Individual city toggles
    selected_cities = []
    city_columns = st.sidebar.columns(2, gap="small")

    for index, city in enumerate(cities):
        if city_columns[index % 2].toggle(
            city.title(),
            value=True,
            key=f"{key_prefix}{city}",
        ):
            selected_cities.append(city)

    return selected_cities