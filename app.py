"""
Zimbabwe Cadastral Database System - Main Streamlit Application
"""

import os
import sys
import streamlit as st
from pathlib import Path

# Add src directory to Python path
sys.path.append(str(Path(__file__).parent / "src"))

# Import modules
from src.utils.helpers import setup_logging, display_error_message, display_success_message
from src.database.config import init_database

# Page configuration
st.set_page_config(
    page_title="Zimbabwe Cadastral Database System",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Setup logging
setup_logging()

# Custom CSS for better styling
st.markdown("""
    <style>
    .main-header {
        background: linear-gradient(90deg, #1e3c72 0%, #2a5298 100%);
        padding: 1rem;
        border-radius: 10px;
        margin-bottom: 2rem;
    }
    .main-header h1 {
        color: white;
        text-align: center;
        margin: 0;
    }
    .sidebar-info {
        padding: 1rem;
        background-color: #f0f2f6;
        border-radius: 10px;
        margin-bottom: 1rem;
    }
    .metric-card {
        background: white;
        padding: 1rem;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        margin-bottom: 1rem;
    }
    </style>
""", unsafe_allow_html=True)

def main():
    """Main application function"""
    # Header and notice for multi-page migration
    st.markdown("""
        <div class="main-header">
            <h1>Zimbabwe Cadastral Database System</h1>
            <p style="color: white; text-align: center; margin: 0;">
                Digital Land Administration for Modern Zimbabwe
            </p>
        </div>
    """, unsafe_allow_html=True)
    st.info("This app has been refactored into Streamlit multi-pages under the 'pages/' directory. Use the left sidebar to navigate.")
    with st.expander("Quick database setup"):
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Test Database Connection"):
                try:
                    from src.database.config import db_connection
                    if db_connection.test_connection():
                        st.success("Database connection successful!")
                    else:
                        st.error("Database connection failed. Check your configuration.")
                except Exception as e:
                    st.error(f"Connection error: {str(e)}")
        with col2:
            if st.button("Initialize Database"):
                try:
                    from src.database.config import init_database
                    success = init_database()
                    if success:
                        st.session_state.db_initialized = True
                        st.success("Database initialized successfully!")
                    else:
                        st.error("Database initialization failed.")
                except Exception as e:
                    st.error(f"Initialization error: {str(e)}")
    return
    
    # Sidebar navigation
    with st.sidebar:
        st.markdown("""
            <div class="sidebar-info">
                <h3>🇿🇼 System Overview</h3>
                <p>Comprehensive cadastral data management for Zimbabwe's land administration needs.</p>
            </div>
        """, unsafe_allow_html=True)
        
        # Navigation
        page = st.selectbox(
            "Navigate to:",
            [
                "🏠 Home Dashboard",
                "🗺️ Map Viewer", 
                "🔍 Search & Query",
                "📊 Reports & Analytics",
                "⚙️ Data Management",
                "🔧 System Setup"
            ]
        )
    
    # Initialize database connection check
    if "db_initialized" not in st.session_state:
        st.session_state.db_initialized = False
    
    # Main content area
    if page == "🏠 Home Dashboard":
        show_home_dashboard()
    elif page == "🗺️ Map Viewer":
        show_map_viewer()
    elif page == "🔍 Search & Query":
        show_search_query()
    elif page == "📊 Reports & Analytics":
        show_reports_analytics()
    elif page == "⚙️ Data Management":
        show_data_management()
    elif page == "🔧 System Setup":
        show_system_setup()

def show_home_dashboard():
    """Display home dashboard"""
    st.header("📊 Dashboard Overview")
    
    # Check database connection
    if not st.session_state.db_initialized:
        st.warning("⚠️ Database not initialized. Please go to System Setup to configure the database.")
        return
    
    try:
        from src.database.operations import cadastral_ops
        
        # Get statistics
        stats = cadastral_ops.get_database_statistics()
        
        # Display metrics in columns
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.markdown("""
                <div class="metric-card">
                    <h3 style="color: #1e3c72;">🏠 Total Parcels</h3>
                    <h2>{:,}</h2>
                </div>
            """.format(stats.get('total_parcels', 0)), unsafe_allow_html=True)
        
        with col2:
            st.markdown("""
                <div class="metric-card">
                    <h3 style="color: #2a5298;">👥 Total Owners</h3>
                    <h2>{:,}</h2>
                </div>
            """.format(stats.get('total_owners', 0)), unsafe_allow_html=True)
        
        with col3:
            st.markdown("""
                <div class="metric-card">
                    <h3 style="color: #27ae60;">🌍 Total Area</h3>
                    <h2>{:,.0f} ha</h2>
                </div>
            """.format(stats.get('total_area_hectares', 0)), unsafe_allow_html=True)
        
        with col4:
            st.markdown("""
                <div class="metric-card">
                    <h3 style="color: #e74c3c;">📋 Survey Plans</h3>
                    <h2>{:,}</h2>
                </div>
            """.format(stats.get('total_survey_plans', 0)), unsafe_allow_html=True)
        
        # Land use distribution chart
        st.subheader("📈 Land Use Distribution")
        
        if stats.get('land_use_distribution'):
            import plotly.express as px
            import pandas as pd
            
            df = pd.DataFrame(stats['land_use_distribution'])
            df = df.dropna()
            
            if not df.empty:
                fig = px.pie(
                    df, 
                    values='count', 
                    names='type_name',
                    title='Parcels by Land Use Type'
                )
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No land use data available.")
        else:
            st.info("No land use distribution data available.")
        
        # Recent activity placeholder
        st.subheader("🕒 Recent Activity")
        st.info("Recent activity tracking will be implemented with audit logging.")
        
    except Exception as e:
        display_error_message(f"Error loading dashboard data: {str(e)}")

def show_map_viewer():
    """Display map viewer"""
    st.header("🗺️ Interactive Map Viewer")
    
    if not st.session_state.db_initialized:
        st.warning("⚠️ Database not initialized. Please go to System Setup first.")
        return
    
    try:
        from src.utils.helpers import create_base_map, HARARE_CENTER
        import folium
        from streamlit_folium import st_folium
        
        # Map controls
        col1, col2 = st.columns([3, 1])
        
        with col2:
            st.subheader("Map Controls")
            
            # Center location
            map_center = st.selectbox(
                "Center Map On:",
                ["Harare", "Bulawayo", "Custom"],
                key="map_center"
            )
            
            if map_center == "Custom":
                custom_lat = st.number_input("Latitude", value=-17.8292, format="%.6f")
                custom_lon = st.number_input("Longitude", value=31.0522, format="%.6f")
                center = (custom_lat, custom_lon)
            elif map_center == "Bulawayo":
                center = (-20.1678, 28.5906)
            else:
                center = HARARE_CENTER
            
            # Zoom level
            zoom_level = st.slider("Zoom Level", 6, 18, 10)
            
            # Display options
            st.subheader("Display Options")
            show_sample_parcels = st.checkbox("Show Sample Parcels", value=True)
            
        with col1:
            # Create and display map
            m = create_base_map(center, zoom_level)
            
            # Add sample parcels if requested
            if show_sample_parcels:
                from src.utils.helpers import load_sample_geometries
                
                # Add sample markers for demonstration
                sample_locations = [
                    {"lat": -17.8292, "lon": 31.0522, "name": "Harare CBD"},
                    {"lat": -17.8200, "lon": 31.0500, "name": "Borrowdale"},
                    {"lat": -17.8400, "lon": 31.0600, "name": "Msasa Industrial"}
                ]
                
                for location in sample_locations:
                    folium.Marker(
                        [location["lat"], location["lon"]],
                        popup=location["name"],
                        tooltip=f"Click for {location['name']} details"
                    ).add_to(m)
            
            # Display map
            map_data = st_folium(m, width=700, height=500, returned_objects=["last_clicked"])
            
            # Show clicked information
            if map_data["last_clicked"]:
                st.success(f"📍 Clicked coordinates: {map_data['last_clicked']['lat']:.6f}, {map_data['last_clicked']['lng']:.6f}")
        
    except Exception as e:
        display_error_message(f"Error loading map: {str(e)}")

def show_search_query():
    """Display search and query interface"""
    st.header("🔍 Search & Query")
    
    if not st.session_state.db_initialized:
        st.warning("⚠️ Database not initialized. Please go to System Setup first.")
        return
    
    try:
        from src.database.operations import cadastral_ops
        import pandas as pd
        
        # Search tabs
        tab1, tab2, tab3 = st.tabs(["👥 Owner Search", "🏠 Parcel Search", "🌍 Spatial Search"])
        
        with tab1:
            st.subheader("Search by Owner")
            search_term = st.text_input("Enter owner name or company:", placeholder="e.g., Jonathan Moyo")
            
            if st.button("🔍 Search Owners", key="search_owners"):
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
            
            if st.button("🔍 Search Area", key="search_area"):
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
            st.info("🚧 Spatial search functionality will be implemented with actual parcel geometries.")
            
            col1, col2 = st.columns(2)
            with col1:
                search_lat = st.number_input("Latitude", value=-17.8292, format="%.6f")
                search_radius = st.slider("Search Radius (meters)", 100, 5000, 1000)
            
            with col2:
                search_lon = st.number_input("Longitude", value=31.0522, format="%.6f")
            
            if st.button("🔍 Spatial Search", key="spatial_search"):
                st.info("This will search for parcels within the specified radius of the coordinates.")
        
    except Exception as e:
        display_error_message(f"Error in search functionality: {str(e)}")

def show_reports_analytics():
    """Display reports and analytics"""
    st.header("📊 Reports & Analytics")
    
    if not st.session_state.db_initialized:
        st.warning("⚠️ Database not initialized. Please go to System Setup first.")
        return
    
    try:
        from src.database.operations import cadastral_ops
        import pandas as pd
        
        # Report tabs
        tab1, tab2, tab3 = st.tabs(["📋 Ownership Report", "📈 Land Use Analysis", "🗂️ Export Data"])
        
        with tab1:
            st.subheader("Ownership Report")
            
            area_filter = st.text_input("Filter by area (optional):", placeholder="e.g., Borrowdale")
            
            if st.button("Generate Ownership Report"):
                report_data = cadastral_ops.get_ownership_report(area_filter if area_filter else None)
                
                if report_data:
                    df = pd.DataFrame(report_data)
                    st.success(f"Generated report with {len(report_data)} records")
                    
                    # Display summary metrics
                    col1, col2 = st.columns(2)
                    with col1:
                        total_owners = len(df)
                        st.metric("Total Owners", total_owners)
                    
                    with col2:
                        total_area = df['total_area'].sum() if 'total_area' in df.columns else 0
                        st.metric("Total Area (ha)", f"{total_area:,.2f}")
                    
                    # Display data table
                    st.dataframe(df, use_container_width=True)
                else:
                    st.info("No ownership data found.")
        
        with tab2:
            st.subheader("Land Use Analysis")
            
            # Get statistics for land use analysis
            stats = cadastral_ops.get_database_statistics()
            
            if stats.get('land_use_distribution'):
                import plotly.express as px
                
                df = pd.DataFrame(stats['land_use_distribution'])
                df = df.dropna()
                
                if not df.empty:
                    # Pie chart
                    fig_pie = px.pie(df, values='count', names='type_name', title='Land Use Distribution by Count')
                    st.plotly_chart(fig_pie, use_container_width=True)
                    
                    # Bar chart
                    fig_bar = px.bar(df, x='type_name', y='total_area', title='Land Use Distribution by Area (hectares)')
                    st.plotly_chart(fig_bar, use_container_width=True)
                    
                    # Data table
                    st.subheader("Detailed Land Use Data")
                    st.dataframe(df, use_container_width=True)
                else:
                    st.info("No land use data available for analysis.")
            else:
                st.info("No land use distribution data available.")
        
        with tab3:
            st.subheader("Export Data")
            
            export_option = st.selectbox(
                "Select data to export:",
                ["All Parcels", "All Owners", "Survey Plans", "Custom Query"]
            )
            
            export_format = st.selectbox(
                "Export format:",
                ["CSV", "Excel", "JSON"]
            )
            
            if st.button("📥 Export Data"):
                st.info(f"Exporting {export_option} data in {export_format} format...")
                # Export functionality would be implemented here
                display_success_message("Export functionality will be implemented with actual data.")
        
    except Exception as e:
        display_error_message(f"Error in reports section: {str(e)}")

def show_data_management():
    """Display data management interface"""
    st.header("⚙️ Data Management")
    
    # Tabs for different management functions
    tab1, tab2, tab3 = st.tabs(["📤 Import Data", "✏️ Add Records", "🗃️ Database Info"])
    
    with tab1:
        st.subheader("Import Cadastral Data")
        
        uploaded_file = st.file_uploader(
            "Choose a GeoJSON or Shapefile",
            type=['geojson', 'json', 'shp', 'zip'],
            help="Upload cadastral data in GeoJSON or Shapefile format"
        )
        
        if uploaded_file is not None:
            st.success(f"File uploaded: {uploaded_file.name}")
            st.info("🚧 File processing functionality will be implemented.")
    
    with tab2:
        st.subheader("Add New Records")
        
        record_type = st.selectbox("Record Type:", ["Parcel", "Owner", "Surveyor", "Survey Plan"])
        
        if record_type == "Owner":
            with st.form("add_owner_form"):
                st.subheader("Add New Owner")
                
                owner_type = st.selectbox("Owner Type:", ["INDIVIDUAL", "COMPANY", "GOVERNMENT", "TRUST"])
                
                if owner_type == "INDIVIDUAL":
                    first_name = st.text_input("First Name*", placeholder="e.g., Jonathan")
                    last_name = st.text_input("Last Name*", placeholder="e.g., Moyo")
                    company_name = None
                else:
                    first_name = last_name = None
                    company_name = st.text_input("Company Name*", placeholder="e.g., ABC Holdings Ltd")
                
                national_id = st.text_input("National ID", placeholder="e.g., 63-123456X63")
                phone_number = st.text_input("Phone Number", placeholder="e.g., +263772123456")
                email = st.text_input("Email", placeholder="e.g., owner@example.com")
                postal_address = st.text_area("Postal Address")
                
                if st.form_submit_button("➕ Add Owner"):
                    if (owner_type == "INDIVIDUAL" and first_name and last_name) or \
                       (owner_type != "INDIVIDUAL" and company_name):
                        
                        owner_data = {
                            'owner_type': owner_type,
                            'first_name': first_name,
                            'last_name': last_name,
                            'company_name': company_name,
                            'national_id': national_id,
                            'phone_number': phone_number,
                            'email': email,
                            'postal_address': postal_address
                        }
                        
                        st.success("Owner data prepared for insertion.")
                        st.json(owner_data)
                    else:
                        st.error("Please fill in required fields.")
        
        else:
            st.info(f"🚧 {record_type} creation form will be implemented.")
    
    with tab3:
        st.subheader("Database Information")
        
        if st.session_state.db_initialized:
            try:
                from src.database.operations import cadastral_ops
                
                stats = cadastral_ops.get_database_statistics()
                
                # Display database stats
                col1, col2 = st.columns(2)
                
                with col1:
                    st.metric("Total Parcels", stats.get('total_parcels', 0))
                    st.metric("Total Owners", stats.get('total_owners', 0))
                
                with col2:
                    st.metric("Survey Plans", stats.get('total_survey_plans', 0))
                    st.metric("Active Surveyors", stats.get('active_surveyors', 0))
                
                st.metric("Total Area", f"{stats.get('total_area_hectares', 0):,.2f} hectares")
                
                # Reference data
                st.subheader("Reference Data")
                
                if st.button("Show Land Use Types"):
                    land_use_types = cadastral_ops.get_land_use_types()
                    if land_use_types:
                        df = pd.DataFrame(land_use_types)
                        st.dataframe(df, use_container_width=True)
                
                if st.button("Show Administrative Units"):
                    admin_units = cadastral_ops.get_administrative_units()
                    if admin_units:
                        df = pd.DataFrame(admin_units)
                        st.dataframe(df, use_container_width=True)
                        
            except Exception as e:
                display_error_message(f"Error loading database info: {str(e)}")
        else:
            st.warning("Database not initialized. Please configure in System Setup.")

def show_system_setup():
    """Display system setup and configuration"""
    st.header("🔧 System Setup")
    
    # Database setup section
    st.subheader("Database Configuration")
    
    # Check if .env file exists
    env_exists = os.path.exists('.env')
    
    if not env_exists:
        st.warning("⚠️ Environment file (.env) not found. Please create one from .env.example")
        
        if st.button("📋 Show .env Template"):
            st.code("""
# Database Configuration
DB_HOST=localhost
DB_PORT=5432
DB_NAME=cadastral_db
DB_USER=postgres
DB_PASSWORD=your_password_here

# Application Settings
APP_TITLE=Zimbabwe Cadastral Database System
DEBUG_MODE=True
            """)
    else:
        st.success("✅ Environment file found")
    
    # Database initialization
    st.subheader("Database Initialization")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("🔄 Test Database Connection"):
            try:
                from src.database.config import db_connection
                
                if db_connection.test_connection():
                    display_success_message("Database connection successful!")
                else:
                    display_error_message("Database connection failed. Check your configuration.")
                    
            except Exception as e:
                display_error_message(f"Connection error: {str(e)}")
    
    with col2:
        if st.button("🏗️ Initialize Database"):
            try:
                success = init_database()
                if success:
                    st.session_state.db_initialized = True
                    display_success_message("Database initialized successfully!")
                else:
                    display_error_message("Database initialization failed.")
                    
            except Exception as e:
                display_error_message(f"Initialization error: {str(e)}")
    
    # Sample data section
    st.subheader("Sample Data")
    
    if st.button("📊 Load Sample Data"):
        display_info_message("Sample data loading will be implemented.")
    
    # System information
    st.subheader("System Information")
    
    import platform
    
    system_info = {
        "Python Version": platform.python_version(),
        "Operating System": platform.system(),
        "Platform": platform.platform(),
        "Streamlit Version": st.__version__
    }
    
    for key, value in system_info.items():
        st.text(f"{key}: {value}")

if __name__ == "__main__":
    main()