import streamlit as st
from src.utils.helpers import create_base_map, HARARE_CENTER
import folium
from streamlit_folium import st_folium

if "db_initialized" not in st.session_state:
    st.session_state.db_initialized = False

st.header("Map Viewer")

if not st.session_state.db_initialized:
    st.warning("Database not initialized. Please open the 'System Setup' page first.")

col1, col2 = st.columns([3, 1])

with col2:
    st.subheader("Map Controls")

    map_center = st.selectbox("Center Map On:", ["Harare", "Bulawayo", "Custom"], key="map_center")

    if map_center == "Custom":
        custom_lat = st.number_input("Latitude", value=-17.8292, format="%.6f")
        custom_lon = st.number_input("Longitude", value=31.0522, format="%.6f")
        center = (custom_lat, custom_lon)
    elif map_center == "Bulawayo":
        center = (-20.1678, 28.5906)
    else:
        center = HARARE_CENTER

    zoom_level = st.slider("Zoom Level", 6, 18, 10)

with col1:
    m = create_base_map(center, zoom_level)

    map_data = st_folium(m, width=900, height=550, returned_objects=["last_clicked"]) 

    if map_data and map_data.get("last_clicked"):
        st.success(
            f"Clicked coordinates: {map_data['last_clicked']['lat']:.6f}, {map_data['last_clicked']['lng']:.6f}"
        )
