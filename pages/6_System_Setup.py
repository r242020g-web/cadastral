import os
import platform
import streamlit as st
from src.utils.helpers import (
    display_success_message,
    display_error_message,
    display_info_message,
)
from src.database.config import init_database, db_connection

st.header("System Setup")

st.subheader("Database Configuration")

env_exists = os.path.exists(".env")
if not env_exists:
    st.warning("Environment file (.env) not found. Please create one from .env.example")
    if st.button("Show .env Template"):
        st.code(
            """
# Database Configuration
DB_HOST=localhost
DB_PORT=5432
DB_NAME=cadastral_db
DB_USER=postgres
DB_PASSWORD=your_password_here

# Application Settings
APP_TITLE=Zimbabwe Cadastral Database System
DEBUG_MODE=True
            """
        )
else:
    st.success("Environment file found")

st.subheader("Database Initialization")

col1, col2 = st.columns(2)
with col1:
    if st.button("Test Database Connection"):
        try:
            if db_connection.test_connection():
                display_success_message("Database connection successful!")
            else:
                display_error_message("Database connection failed. Check your configuration.")
        except Exception as e:
            display_error_message(f"Connection error: {e}")

with col2:
    if st.button("Initialize Database"):
        try:
            success = init_database()
            if success:
                st.session_state.db_initialized = True
                display_success_message("Database initialized successfully!")
            else:
                display_error_message("Database initialization failed.")
        except Exception as e:
            display_error_message(f"Initialization error: {e}")

st.subheader("System Information")
info = {
    "Python Version": platform.python_version(),
    "Operating System": platform.system(),
    "Platform": platform.platform(),
}
for k, v in info.items():
    st.text(f"{k}: {v}")
