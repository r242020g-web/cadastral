import logging
from typing import Dict, Any, Tuple
import folium
from folium import plugins
import streamlit as st

# Zimbabwe-specific constants
HARARE_CENTER = (-17.8292, 31.0522)
BULAWAYO_CENTER = (-20.1678, 28.5906)

def setup_logging():
    """Setup application logging"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('cadastral_app.log'),
            logging.StreamHandler()
        ]
    )

def create_base_map(center: Tuple[float, float] = HARARE_CENTER, zoom: int = 10) -> folium.Map:
    """Create base Folium map centered on Zimbabwe location"""
    m = folium.Map(
        location=center,
        zoom_start=zoom,
        tiles='OpenStreetMap',
        prefer_canvas=True
    )
    
    # Add different tile layers
    folium.TileLayer('CartoDB positron', name='Light Mode').add_to(m)
    folium.TileLayer(
        tiles='https://{s}.tile.opentopomap.org/{z}/{x}/{y}.png',
        name='Terrain',
        attr='Map data: OpenStreetMap contributors, SRTM | Map style: OpenTopoMap (CC-BY-SA)',
        max_zoom=17
    ).add_to(m)
    
    # Add fullscreen button
    plugins.Fullscreen().add_to(m)
    
    # Add measure tool
    plugins.MeasureControl().add_to(m)
    
    # Layer control
    folium.LayerControl().add_to(m)
    
    return m

def display_success_message(message: str):
    """Display success message with icon"""
    st.success(message)

def display_error_message(message: str):
    """Display error message with icon"""
    st.error(message)

def display_info_message(message: str):
    """Display info message with icon"""
    st.info(message)