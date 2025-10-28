import streamlit as st

if "db_initialized" not in st.session_state:
    st.session_state.db_initialized = False

st.header("Search & Query")

if not st.session_state.db_initialized:
    st.warning("Database not initialized. Please open the 'System Setup' page first.")
else:
    from src.database.operations import cadastral_ops
    import pandas as pd

    tab1, tab2, tab3 = st.tabs(["Owner Search", "Parcel Search", "Spatial Search"])

    with tab1:
        st.subheader("Search by Owner")
        search_term = st.text_input("Enter owner name or company:", placeholder="e.g., Jonathan Moyo")
        if st.button("Search Owners", key="search_owners"):
            if search_term:
                results = cadastral_ops.search_parcels_by_owner(search_term)
                if results:
                    df = pd.DataFrame(results)
                    st.success(f"Found {len(results)} results")
                    st.dataframe(df, use_container_width=True)
                else:
                    st.info("No parcels found for this owner.")
            else:
                st.warning("Please enter a search term.")

    with tab2:
        st.subheader("Search by Area/Location")
        area_search = st.text_input("Enter suburb/township:", placeholder="e.g., Borrowdale")
        if st.button("Search Area", key="search_area"):
            if area_search:
                results = cadastral_ops.get_parcels_by_area(area_search)
                if results:
                    df = pd.DataFrame(results)
                    st.success(f"Found {len(results)} parcels in {area_search}")
                    st.dataframe(df, use_container_width=True)
                else:
                    st.info(f"No parcels found in {area_search}.")
            else:
                st.warning("Please enter an area name.")

    with tab3:
        st.subheader("Spatial Search")
        col1, col2 = st.columns(2)
        with col1:
            search_lat = st.number_input("Latitude", value=-17.8292, format="%.6f")
            search_radius = st.slider("Search Radius (meters)", 100, 5000, 1000)
        with col2:
            search_lon = st.number_input("Longitude", value=31.0522, format="%.6f")
        if st.button("Spatial Search", key="spatial_search"):
            results = cadastral_ops.get_parcels_within_distance(search_lat, search_lon, search_radius)
            if results:
                df = pd.DataFrame(results)
                st.success(f"Found {len(results)} parcels within {search_radius}m")
                st.dataframe(df, use_container_width=True)
            else:
                st.info("No parcels found within the specified radius.")
