import streamlit as st

if "db_initialized" not in st.session_state:
    st.session_state.db_initialized = False

st.title("Zimbabwe Cadastral Database System")
st.caption("Digital Land Administration for Modern Zimbabwe")

st.header("Dashboard Overview")

if not st.session_state.db_initialized:
    st.warning("Database not initialized. Please open the 'System Setup' page to configure the database.")
else:
    try:
        from src.database.operations import cadastral_ops
        import pandas as pd
        import plotly.express as px

        stats = cadastral_ops.get_database_statistics()

        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.markdown(
                f"""
                <div class="metric-card" style="background:white;padding:1rem;border-radius:10px;box-shadow:0 2px 4px rgba(0,0,0,0.1);margin-bottom:1rem;">
                    <h3 style="color:#1e3c72;">Total Parcels</h3>
                    <h2>{stats.get('total_parcels', 0):,}</h2>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with col2:
            st.markdown(
                f"""
                <div class="metric-card" style="background:white;padding:1rem;border-radius:10px;box-shadow:0 2px 4px rgba(0,0,0,0.1);margin-bottom:1rem;">
                    <h3 style="color:#2a5298;">Total Owners</h3>
                    <h2>{stats.get('total_owners', 0):,}</h2>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with col3:
            st.markdown(
                f"""
                <div class="metric-card" style="background:white;padding:1rem;border-radius:10px;box-shadow:0 2px 4px rgba(0,0,0,0.1);margin-bottom:1rem;">
                    <h3 style="color:#27ae60;">Total Area</h3>
                    <h2>{stats.get('total_area_hectares', 0):,.0f} ha</h2>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with col4:
            st.markdown(
                f"""
                <div class="metric-card" style="background:white;padding:1rem;border-radius:10px;box-shadow:0 2px 4px rgba(0,0,0,0.1);margin-bottom:1rem;">
                    <h3 style="color:#e74c3c;">Survey Plans</h3>
                    <h2>{stats.get('total_survey_plans', 0):,}</h2>
                </div>
                """,
                unsafe_allow_html=True,
            )

        st.subheader("Land Use Distribution")
        dist = stats.get("land_use_distribution", [])
        if dist:
            df = pd.DataFrame(dist).dropna()
            if not df.empty:
                fig = px.pie(df, values="count", names="type_name", title="Parcels by Land Use Type")
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No land use data available.")
        else:
            st.info("No land use distribution data available.")

        st.subheader("Recent Activity")
        st.info("Recent activity tracking will be implemented with audit logging.")
    except Exception as e:
        st.error(f"Error loading dashboard data: {e}")
