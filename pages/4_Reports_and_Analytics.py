import streamlit as st

if "db_initialized" not in st.session_state:
    st.session_state.db_initialized = False

st.header("Reports & Analytics")

if not st.session_state.db_initialized:
    st.warning("Database not initialized. Please open the 'System Setup' page first.")
else:
    try:
        from src.database.operations import cadastral_ops
        import pandas as pd
        import plotly.express as px

        tab1, tab2 = st.tabs(["Ownership Report", "Land Use Analysis"])

        with tab1:
            st.subheader("Ownership Report")
            area_filter = st.text_input("Filter by area (optional):", placeholder="e.g., Borrowdale")
            if st.button("Generate Ownership Report"):
                report_data = cadastral_ops.get_ownership_report(area_filter if area_filter else None)
                if report_data:
                    df = pd.DataFrame(report_data)
                    st.success(f"Generated report with {len(report_data)} records")
                    col1, col2 = st.columns(2)
                    with col1:
                        st.metric("Total Owners", len(df))
                    with col2:
                        total_area = df['total_area'].sum() if 'total_area' in df.columns else 0
                        st.metric("Total Area (ha)", f"{total_area:,.2f}")
                    st.dataframe(df, use_container_width=True)
                else:
                    st.info("No ownership data found.")

        with tab2:
            st.subheader("Land Use Analysis")
            stats = cadastral_ops.get_database_statistics()
            dist = stats.get('land_use_distribution') or []
            if dist:
                df = pd.DataFrame(dist).dropna()
                if not df.empty:
                    fig_pie = px.pie(df, values='count', names='type_name', title='Land Use Distribution by Count')
                    st.plotly_chart(fig_pie, use_container_width=True)
                    fig_bar = px.bar(df, x='type_name', y='total_area', title='Land Use by Area (ha)')
                    st.plotly_chart(fig_bar, use_container_width=True)
                    st.subheader("Detailed Land Use Data")
                    st.dataframe(df, use_container_width=True)
                else:
                    st.info("No land use data available for analysis.")
            else:
                st.info("No land use distribution data available.")
    except Exception as e:
        st.error(f"Error in reports section: {e}")
