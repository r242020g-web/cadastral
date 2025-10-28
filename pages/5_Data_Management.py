import streamlit as st
import os
import tempfile
import zipfile
import time
import geopandas as gpd
from shapely.geometry import MultiPolygon

st.header("Data Management")

# Tabs for different management functions
tab1, tab2 = st.tabs(["Add Records", "Database Info"])

with tab1:
    st.subheader("Add New Records")

    record_type = st.selectbox("Record Type:", ["Parcel", "Owner", "Surveyor", "Survey Plan", "Land Use Type", "Administrative Unit", "Parcel Ownership"]) 

    from src.database.operations import cadastral_ops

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

            if st.form_submit_button("Add Owner"):
                if (owner_type == "INDIVIDUAL" and first_name and last_name) or (
                    owner_type != "INDIVIDUAL" and company_name
                ):
                    owner_data = {
                        "owner_type": owner_type,
                        "first_name": first_name,
                        "last_name": last_name,
                        "company_name": company_name,
                        "national_id": national_id,
                        "phone_number": phone_number,
                        "email": email,
                        "postal_address": postal_address,
                    }
                    new_id = cadastral_ops.create_owner(owner_data)
                    st.success(f"Owner created with ID {new_id}")
                else:
                    st.error("Please fill in required fields.")

    elif record_type == "Surveyor":
        with st.form("add_surveyor_form"):
            st.subheader("Add New Surveyor")
            registration_number = st.text_input("Registration Number*")
            first_name = st.text_input("First Name*")
            last_name = st.text_input("Last Name*")
            company_name = st.text_input("Company Name")
            license_type = st.selectbox("License Type", ["LAND_SURVEYOR", "MINE_SURVEYOR"]) 
            license_expiry_date = st.date_input("License Expiry Date", value=None)
            contact_phone = st.text_input("Phone")
            contact_email = st.text_input("Email")
            physical_address = st.text_area("Physical Address")
            if st.form_submit_button("Add Surveyor"):
                if registration_number and first_name and last_name:
                    data = {
                        "registration_number": registration_number,
                        "first_name": first_name,
                        "last_name": last_name,
                        "company_name": company_name,
                        "license_type": license_type,
                        "license_expiry_date": license_expiry_date,
                        "contact_phone": contact_phone,
                        "contact_email": contact_email,
                        "physical_address": physical_address,
                        "is_active": True,
                    }
                    new_id = cadastral_ops.create_surveyor(data)
                    st.success(f"Surveyor created with ID {new_id}")
                else:
                    st.error("Registration number, first and last name are required.")

    elif record_type == "Survey Plan":
        with st.form("add_survey_plan_form"):
            st.subheader("Add New Survey Plan")
            plan_number = st.text_input("Plan Number*")
            surveyors = cadastral_ops.get_surveyors()
            surveyor_label_map = {f"{s['name']} ({s['registration_number']})": s['surveyor_id'] for s in surveyors}
            surveyor_label = st.selectbox("Surveyor", list(surveyor_label_map.keys()) or ["None"]) 
            surveyor_id = surveyor_label_map[surveyor_label] if surveyors else None
            survey_date = st.date_input("Survey Date*", value=None)
            survey_purpose = st.text_input("Survey Purpose")
            coordinate_system = st.text_input("Coordinate System", value="UTM35S")
            datum = st.text_input("Datum", value="WGS84")
            scale_ratio = st.text_input("Scale Ratio", placeholder="e.g., 1:1000")
            approval_date = st.date_input("Approval Date", value=None)
            approval_authority = st.text_input("Approval Authority")
            notes = st.text_area("Notes")
            status = st.selectbox("Status", ["DRAFT", "APPROVED", "SUPERSEDED"], index=0)
            plan_zip = st.file_uploader("Attach Survey Plan Files (.zip)", type=["zip"], key="survey_plan_zip")
            if st.form_submit_button("Add Survey Plan"):
                if plan_number and survey_date and plan_zip is not None:
                    # Save ZIP to uploads folder with a unique filename
                    with tempfile.NamedTemporaryFile(delete=False, suffix=".zip") as tmp:
                        tmp.write(plan_zip.read())
                        tmp_path = tmp.name
                    # Validate zip has files
                    try:
                        with zipfile.ZipFile(tmp_path) as zf:
                            if len(zf.namelist()) == 0:
                                st.error("ZIP appears to be empty.")
                                os.unlink(tmp_path)
                                st.stop()
                    except zipfile.BadZipFile:
                        st.error("Uploaded file is not a valid ZIP archive.")
                        os.unlink(tmp_path)
                        st.stop()

                    upload_dir = os.path.join("data", "uploads", "survey_plans")
                    os.makedirs(upload_dir, exist_ok=True)
                    safe_plan_number = "".join(ch for ch in plan_number if ch.isalnum() or ch in ("-", "_")) or "survey_plan"
                    dest_path = os.path.join(upload_dir, f"{safe_plan_number}_{int(time.time())}.zip")
                    # Move tmp zip to destination
                    with open(tmp_path, "rb") as src, open(dest_path, "wb") as dst:
                        dst.write(src.read())
                    os.unlink(tmp_path)

                    data = {
                        "plan_number": plan_number,
                        "surveyor_id": surveyor_id,
                        "survey_date": survey_date,
                        "survey_purpose": survey_purpose,
                        "coordinate_system": coordinate_system,
                        "datum": datum,
                        "scale_ratio": scale_ratio,
                        "approval_date": approval_date,
                        "approval_authority": approval_authority,
                        "plan_file_path": dest_path,
                        "notes": notes,
                        "status": status,
                    }
                    new_id = cadastral_ops.create_survey_plan(data)
                    st.success(f"Survey plan created with ID {new_id}")
                else:
                    st.error("Plan number, survey date, and a zipped folder are required.")

    elif record_type == "Land Use Type":
        with st.form("add_lut_form"):
            st.subheader("Add Land Use Type")
            type_code = st.text_input("Type Code*")
            type_name = st.text_input("Type Name*")
            category = st.text_input("Category")
            subcategory = st.text_input("Subcategory")
            description = st.text_area("Description")
            if st.form_submit_button("Add Land Use Type"):
                if type_code and type_name:
                    data = {
                        "type_code": type_code,
                        "type_name": type_name,
                        "category": category,
                        "subcategory": subcategory,
                        "description": description,
                        "is_active": True,
                    }
                    new_id = cadastral_ops.create_land_use_type(data)
                    st.success(f"Land use type created with ID {new_id}")
                else:
                    st.error("Type code and type name are required.")

    elif record_type == "Administrative Unit":
        with st.form("add_admin_unit_form"):
            st.subheader("Add Administrative Unit")
            unit_code = st.text_input("Unit Code*")
            unit_name = st.text_input("Unit Name*")
            unit_type = st.selectbox("Unit Type*", ["PROVINCE", "DISTRICT", "MUNICIPALITY", "WARD"]) 
            parent_options = cadastral_ops.get_administrative_units()
            parent_map = {f"{u['unit_name']} ({u['unit_code']})": u['unit_id'] for u in parent_options}
            parent_label = st.selectbox("Parent Unit (optional)", ["None"] + list(parent_map.keys()))
            parent_unit_id = None if parent_label == "None" else parent_map[parent_label]
            admin_zip = st.file_uploader("Upload Administrative Unit Shapefile (.zip)", type=["zip"], key="admin_zip")
            if st.form_submit_button("Add Administrative Unit"):
                if unit_code and unit_name and unit_type and admin_zip is not None:
                    with tempfile.NamedTemporaryFile(delete=False, suffix=".zip") as tmp:
                        tmp.write(admin_zip.read())
                        tmp_path = tmp.name
                    shp_path = None
                    with zipfile.ZipFile(tmp_path) as zf:
                        shp_members = [m for m in zf.namelist() if m.lower().endswith('.shp')]
                        if not shp_members:
                            st.error("ZIP must contain a .shp file.")
                            st.stop()
                        shp_path = shp_members[0]
                    gdf = gpd.read_file(f"zip://{tmp_path}!{shp_path}")
                    if gdf.empty:
                        st.error("Shapefile has no features.")
                        st.stop()
                    if gdf.crs is None:
                        st.error("Shapefile CRS (.prj) is missing.")
                        st.stop()
                    gdf = gdf.to_crs(epsg=32735)
                    geom = gdf.geometry.unary_union
                    if geom.geom_type == 'Polygon':
                        geom = MultiPolygon([geom])
                    geometry_wkt = geom.wkt
                    data = {
                        "unit_code": unit_code,
                        "unit_name": unit_name,
                        "unit_type": unit_type,
                        "parent_unit_id": parent_unit_id,
                        "geometry_wkt": geometry_wkt,
                        "is_active": True,
                    }
                    new_id = cadastral_ops.create_administrative_unit(data)
                    st.success(f"Administrative unit created with ID {new_id}")
                else:
                    st.error("Unit code, name, type, and a zipped shapefile are required.")

    elif record_type == "Parcel":
        with st.form("add_parcel_form"):
            st.subheader("Add Parcel")
            parcel_number = st.text_input("Parcel Number*")
            stand_number = st.text_input("Stand Number")
            suburb_township = st.text_input("Suburb/Township")
            admin_units = cadastral_ops.get_administrative_units()
            au_map = {f"{u['unit_name']} ({u['unit_code']})": u['unit_id'] for u in admin_units}
            au_label = st.selectbox("Administrative Unit", list(au_map.keys()) or ["None"]) 
            administrative_unit_id = au_map[au_label] if admin_units else None
            lut_list = cadastral_ops.get_land_use_types()
            lut_map = {f"{l['type_name']} ({l['type_code']})": l['type_id'] for l in lut_list}
            lut_label = st.selectbox("Land Use Type", list(lut_map.keys()) or ["None"]) 
            land_use_type_id = lut_map[lut_label] if lut_list else None
            survey_plans = cadastral_ops.get_survey_plans()
            sp_map = {p['plan_number']: p['plan_id'] for p in survey_plans}
            sp_label = st.selectbox("Survey Plan (optional)", ["None"] + list(sp_map.keys()))
            survey_plan_id = None if sp_label == "None" else sp_map[sp_label]
            title_deed_number = st.text_input("Title Deed Number")
            parcel_zip = st.file_uploader("Upload Parcel Shapefile (.zip)", type=["zip"], key="parcel_zip")
            if st.form_submit_button("Add Parcel"):
                if not parcel_number or parcel_zip is None:
                    st.error("Parcel number and a zipped shapefile are required.")
                else:
                    with tempfile.NamedTemporaryFile(delete=False, suffix=".zip") as tmp:
                        tmp.write(parcel_zip.read())
                        tmp_path = tmp.name
                    shp_path = None
                    with zipfile.ZipFile(tmp_path) as zf:
                        shp_members = [m for m in zf.namelist() if m.lower().endswith('.shp')]
                        if not shp_members:
                            st.error("ZIP must contain a .shp file.")
                            st.stop()
                        shp_path = shp_members[0]
                    gdf = gpd.read_file(f"zip://{tmp_path}!{shp_path}")
                    if gdf.empty:
                        st.error("Shapefile has no features.")
                        st.stop()
                    if gdf.crs is None:
                        st.error("Shapefile CRS (.prj) is missing.")
                        st.stop()
                    gdf = gdf.to_crs(epsg=32735)
                    geom = gdf.geometry.unary_union
                    geometry_wkt = geom.wkt
                    data = {
                        "parcel_number": parcel_number,
                        "stand_number": stand_number,
                        "suburb_township": suburb_township,
                        "administrative_unit_id": administrative_unit_id,
                        "land_use_type_id": land_use_type_id,
                        "title_deed_number": title_deed_number,
                        "survey_plan_id": survey_plan_id,
                        "geometry_wkt": geometry_wkt,
                        "status": "ACTIVE",
                    }
                    try:
                        new_id = cadastral_ops.create_parcel(data)
                        st.success(f"Parcel created with ID {new_id}")
                    except Exception as e:
                        st.error(f"Failed to create parcel: {e}")

    elif record_type == "Parcel Ownership":
        with st.form("add_ownership_form"):
            st.subheader("Add Parcel Ownership")
            parcels = cadastral_ops.get_all_parcels(limit=500)
            parcel_map = {f"{p['parcel_number']} (ID {p['parcel_id']})": p['parcel_id'] for p in parcels}
            parcel_label = st.selectbox("Parcel*", list(parcel_map.keys()) or ["None"]) 
            parcel_id = parcel_map[parcel_label] if parcels else None
            owners = cadastral_ops.get_all_owners(limit=500)
            owner_map = {f"{o['full_name']} (ID {o['owner_id']})": o['owner_id'] for o in owners}
            owner_label = st.selectbox("Owner*", list(owner_map.keys()) or ["None"]) 
            owner_id = owner_map[owner_label] if owners else None
            ownership_type = st.selectbox("Ownership Type", ["SOLE", "JOINT", "TRUST", "LEASE"], index=0)
            ownership_percentage = st.number_input("Ownership %", min_value=0.0, max_value=100.0, value=100.0, step=0.1)
            acquisition_date = st.date_input("Acquisition Date*")
            acquisition_method = st.text_input("Acquisition Method")
            acquisition_value = st.number_input("Acquisition Value (ZWL)", min_value=0.0, value=0.0, step=0.1)
            set_current = st.checkbox("Mark as current ownership", value=True)
            if st.form_submit_button("Add Ownership"):
                if parcel_id and owner_id and acquisition_date:
                    data = {
                        "parcel_id": parcel_id,
                        "owner_id": owner_id,
                        "ownership_type": ownership_type,
                        "ownership_percentage": ownership_percentage,
                        "acquisition_date": acquisition_date,
                        "acquisition_method": acquisition_method,
                        "acquisition_value": acquisition_value,
                        "is_current": set_current,
                    }
                    new_id = cadastral_ops.create_parcel_ownership(data)
                    st.success(f"Ownership record created with ID {new_id}")
                else:
                    st.error("Parcel, owner and acquisition date are required.")

with tab2:
    st.subheader("Database Information")

    if st.session_state.get("db_initialized"):
        try:
            from src.database.operations import cadastral_ops
            import pandas as pd

            stats = cadastral_ops.get_database_statistics()

            col1, col2 = st.columns(2)
            with col1:
                st.metric("Total Parcels", stats.get("total_parcels", 0))
                st.metric("Total Owners", stats.get("total_owners", 0))
            with col2:
                st.metric("Survey Plans", stats.get("total_survey_plans", 0))
                st.metric("Active Surveyors", stats.get("active_surveyors", 0))

            st.metric("Total Area", f"{stats.get('total_area_hectares', 0):,.2f} hectares")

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
            st.error(f"Error loading database info: {e}")
    else:
        st.warning("Database not initialized. Please configure in System Setup.")
