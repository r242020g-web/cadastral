# Zimbabwe Cadastral Database System

A comprehensive digital solution for managing Zimbabwe's cadastral data, replacing fragmented paper-based systems with a unified, spatial-enabled database.

## Table of Contents
- [Introduction & Context](#introduction--context)
- [Project Scope](#project-scope)
- [Technology Stack](#technology-stack)
- [Installation](#installation)
- [Database Schema](#database-schema)
- [Usage Examples](#usage-examples)
- [Sample Data](#sample-data)
- [Contributing](#contributing)
- [License](#license)

## Introduction & Context

### Background
Zimbabwe's cadastral systems currently rely on paper-based records scattered across multiple government offices including the Surveyor General's Office, Deeds Registry, and local councils. This fragmentation creates significant challenges:

- **Inefficient land administration** processes
- **Delays in dispute resolution** due to missing or conflicting records  
- **Difficulties in updating** survey records and maintaining accuracy
- **Limited spatial analysis** capabilities for urban planning

This project addresses these challenges by developing a unified, digital cadastral database system aligned with Zimbabwe's National Development Strategy (NDS1).

### Problem Statement
Current cadastral data management in Zimbabwe suffers from:
- Paper-based survey plans prone to damage and loss
- Data scattered across multiple offices with no centralized access
- Limited querying and spatial analysis capabilities
- Manual transcription errors and data inconsistencies

## Project Scope

### Objectives
- ✅ Design and implement a normalized relational database for cadastral data
- ✅ Import sample cadastral data in GeoJSON/Shapefile format relevant to Zimbabwe
- ✅ Develop a Python-based interface for database interaction
- ✅ Implement spatial queries to support land management tasks
- ✅ Demonstrate versioning mechanism for survey plan revisions

### In Scope
- Database schema design with ER diagram
- Sample data from typical Zimbabwean cadastral layouts:
  - Residential stands (medium and high-density)
  - Commercial plots
  - Agricultural lands (A1 and A2 farms)
  - Industrial zones
- Basic CRUD operations (Create, Read, Update, Delete)
- Spatial queries using PostGIS
- **Streamlit web interface** for user interaction
- Interactive maps using Folium
- Data import/export functionality
- Report generation and visualization

### Out of Scope
- Multi-user authentication and role management
- Real-time GPS integration
- Legal compliance validation
- Integration with existing government systems (ZimRA, Deeds Office)
- Production deployment configuration

## Technology Stack

| Component | Technology |
|-----------|------------|
| **Database** | PostgreSQL + PostGIS |
| **Programming Language** | Python 3.8+ |
| **Web Framework** | Streamlit |
| **Libraries** | Psycopg2, GeoPandas, SQLAlchemy, Folium |
| **Data Formats** | GeoJSON, Shapefile |
| **Reporting** | ReportLab (PDF), Matplotlib (plots) |
| **Coordinate System** | WGS84 / UTM Zone 35S (EPSG:32735) |

## Installation

### Prerequisites
- PostgreSQL 12+ with PostGIS extension
- Python 3.8+
- Git

### Database Setup
```bash
# Install PostgreSQL and PostGIS
sudo apt-get install postgresql postgresql-contrib postgis

# Create database
sudo -u postgres createdb cadastral_db
sudo -u postgres psql -d cadastral_db -c "CREATE EXTENSION postgis;"
```

### Python Environment
```bash
# Clone the repository
git clone [repository-url]
cd cadastraldb

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Running the Application
```bash
# Start the Streamlit web application
streamlit run app.py

# The application will be available at http://localhost:8501
```

### Configuration
```bash
# Copy environment template
cp .env.example .env

# Edit database connection settings
nano .env
```

## Database Schema

The cadastral database follows a normalized relational design optimized for spatial data management and Zimbabwe's land administration requirements.

### Entity-Relationship Overview

```
OWNERS (1) ────────── (M) PARCELS (1) ────────── (M) SURVEY_PLANS
   │                     │                         │
   │                     │                         │
   └── OWNERSHIP_HISTORY  └── REVISION_HISTORY     └── SURVEYORS
                          │
                          └── LAND_USE_TYPES
                          │
                          └── ADMINISTRATIVE_UNITS
```

### Core Tables

#### 1. **parcels** - Land Parcel Registry
Central table storing all cadastral parcels in Zimbabwe.

```sql
CREATE TABLE parcels (
    parcel_id SERIAL PRIMARY KEY,
    parcel_number VARCHAR(50) UNIQUE NOT NULL,        -- e.g., "HRE/234/2023"
    stand_number VARCHAR(20),                         -- e.g., "Stand 1234"
    suburb_township VARCHAR(100),                     -- e.g., "Borrowdale"
    administrative_unit_id INTEGER REFERENCES administrative_units(unit_id),
    land_use_type_id INTEGER REFERENCES land_use_types(type_id),
    area_hectares DECIMAL(10,4) NOT NULL,
    area_square_meters DECIMAL(12,2) GENERATED ALWAYS AS (area_hectares * 10000) STORED,
    title_deed_number VARCHAR(50),
    survey_plan_id INTEGER REFERENCES survey_plans(plan_id),
    geometry GEOMETRY(POLYGON, 32735) NOT NULL,       -- UTM Zone 35S for Zimbabwe
    centroid GEOMETRY(POINT, 32735) GENERATED ALWAYS AS (ST_Centroid(geometry)) STORED,
    status VARCHAR(20) DEFAULT 'ACTIVE',              -- ACTIVE, SUBDIVIDED, CONSOLIDATED
    created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT valid_area CHECK (area_hectares > 0)
);
```

#### 2. **owners** - Property Ownership Registry
Stores information about individual and corporate landowners.

```sql
CREATE TABLE owners (
    owner_id SERIAL PRIMARY KEY,
    owner_type VARCHAR(20) NOT NULL,                  -- INDIVIDUAL, COMPANY, GOVERNMENT, TRUST
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    company_name VARCHAR(200),
    national_id VARCHAR(20),                          -- Zimbabwean National ID
    company_registration VARCHAR(50),                 -- Company registration number
    postal_address TEXT,
    physical_address TEXT,
    phone_number VARCHAR(20),
    email VARCHAR(100),
    nationality VARCHAR(50) DEFAULT 'Zimbabwean',
    status VARCHAR(20) DEFAULT 'ACTIVE',
    created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT owner_name_check CHECK (
        (owner_type = 'INDIVIDUAL' AND first_name IS NOT NULL AND last_name IS NOT NULL) OR
        (owner_type != 'INDIVIDUAL' AND company_name IS NOT NULL)
    )
);
```

#### 3. **parcel_ownership** - Current and Historical Ownership
Tracks current ownership and maintains ownership history.

```sql
CREATE TABLE parcel_ownership (
    ownership_id SERIAL PRIMARY KEY,
    parcel_id INTEGER REFERENCES parcels(parcel_id),
    owner_id INTEGER REFERENCES owners(owner_id),
    ownership_type VARCHAR(30) DEFAULT 'SOLE',        -- SOLE, JOINT, TRUST, LEASE
    ownership_percentage DECIMAL(5,2) DEFAULT 100.00,
    acquisition_date DATE NOT NULL,
    acquisition_method VARCHAR(50),                   -- PURCHASE, INHERITANCE, ALLOCATION, GIFT
    acquisition_value DECIMAL(15,2),                  -- In ZWL
    transfer_date DATE,
    is_current BOOLEAN DEFAULT TRUE,
    notes TEXT,
    created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

#### 4. **survey_plans** - Technical Survey Documentation
Stores survey plan details and metadata.

```sql
CREATE TABLE survey_plans (
    plan_id SERIAL PRIMARY KEY,
    plan_number VARCHAR(50) UNIQUE NOT NULL,          -- Official survey plan number
    surveyor_id INTEGER REFERENCES surveyors(surveyor_id),
    survey_date DATE NOT NULL,
    survey_purpose VARCHAR(100),                      -- SUBDIVISION, NEW_SURVEY, BOUNDARY_RECTIFICATION
    coordinate_system VARCHAR(50) DEFAULT 'UTM35S',
    datum VARCHAR(30) DEFAULT 'WGS84',
    scale_ratio VARCHAR(20),                          -- e.g., "1:1000"
    approval_date DATE,
    approval_authority VARCHAR(100),                  -- e.g., "Surveyor General Zimbabwe"
    plan_file_path TEXT,                              -- Path to digital plan file
    notes TEXT,
    status VARCHAR(20) DEFAULT 'DRAFT',               -- DRAFT, APPROVED, SUPERSEDED
    created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

#### 5. **surveyors** - Professional Surveyors Registry
Maintains list of licensed surveyors.

```sql
CREATE TABLE surveyors (
    surveyor_id SERIAL PRIMARY KEY,
    registration_number VARCHAR(20) UNIQUE NOT NULL,  -- Professional registration number
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    company_name VARCHAR(200),
    license_type VARCHAR(50),                         -- LAND_SURVEYOR, MINE_SURVEYOR
    license_expiry_date DATE,
    contact_phone VARCHAR(20),
    contact_email VARCHAR(100),
    physical_address TEXT,
    is_active BOOLEAN DEFAULT TRUE,
    created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

#### 6. **land_use_types** - Land Use Classification
Zimbabwean land use categories.

```sql
CREATE TABLE land_use_types (
    type_id SERIAL PRIMARY KEY,
    type_code VARCHAR(10) UNIQUE NOT NULL,            -- RES, COM, IND, AGR, etc.
    type_name VARCHAR(100) NOT NULL,
    category VARCHAR(50),                             -- RESIDENTIAL, COMMERCIAL, AGRICULTURAL, etc.
    subcategory VARCHAR(100),                         -- HIGH_DENSITY, MEDIUM_DENSITY, A1_FARM, A2_FARM
    description TEXT,
    is_active BOOLEAN DEFAULT TRUE
);

-- Sample data
INSERT INTO land_use_types (type_code, type_name, category, subcategory) VALUES
('RES_HD', 'High Density Residential', 'RESIDENTIAL', 'HIGH_DENSITY'),
('RES_MD', 'Medium Density Residential', 'RESIDENTIAL', 'MEDIUM_DENSITY'),
('RES_LD', 'Low Density Residential', 'RESIDENTIAL', 'LOW_DENSITY'),
('COM_CBD', 'Central Business District', 'COMMERCIAL', 'CBD'),
('IND_LI', 'Light Industrial', 'INDUSTRIAL', 'LIGHT_INDUSTRIAL'),
('AGR_A1', 'A1 Resettlement Farm', 'AGRICULTURAL', 'A1_FARM'),
('AGR_A2', 'A2 Commercial Farm', 'AGRICULTURAL', 'A2_FARM');
```

#### 7. **administrative_units** - Administrative Boundaries
Hierarchical administrative divisions of Zimbabwe.

```sql
CREATE TABLE administrative_units (
    unit_id SERIAL PRIMARY KEY,
    unit_code VARCHAR(20) UNIQUE NOT NULL,
    unit_name VARCHAR(100) NOT NULL,
    unit_type VARCHAR(30) NOT NULL,                   -- PROVINCE, DISTRICT, MUNICIPALITY, WARD
    parent_unit_id INTEGER REFERENCES administrative_units(unit_id),
    geometry GEOMETRY(MULTIPOLYGON, 32735),
    population INTEGER,
    area_km2 DECIMAL(10,2),
    is_active BOOLEAN DEFAULT TRUE,
    created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Sample data
INSERT INTO administrative_units (unit_code, unit_name, unit_type) VALUES
('HAR', 'Harare', 'PROVINCE'),
('HAR_CITY', 'City of Harare', 'MUNICIPALITY'),
('BUL', 'Bulawayo', 'PROVINCE'),
('MASH_E', 'Mashonaland East', 'PROVINCE');
```

#### 8. **revision_history** - Change Tracking
Tracks all changes to parcel records for audit purposes.

```sql
CREATE TABLE revision_history (
    revision_id SERIAL PRIMARY KEY,
    parcel_id INTEGER REFERENCES parcels(parcel_id),
    revision_type VARCHAR(50) NOT NULL,               -- BOUNDARY_CHANGE, SUBDIVISION, CONSOLIDATION
    previous_geometry GEOMETRY(POLYGON, 32735),
    new_geometry GEOMETRY(POLYGON, 32735),
    previous_area DECIMAL(10,4),
    new_area DECIMAL(10,4),
    revision_reason TEXT,
    surveyor_id INTEGER REFERENCES surveyors(surveyor_id),
    approval_date DATE,
    approved_by VARCHAR(100),
    revision_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    notes TEXT
);
```

### Key Indexes for Performance

```sql
-- Spatial indexes
CREATE INDEX idx_parcels_geometry ON parcels USING GIST (geometry);
CREATE INDEX idx_parcels_centroid ON parcels USING GIST (centroid);
CREATE INDEX idx_admin_units_geometry ON administrative_units USING GIST (geometry);

-- Attribute indexes
CREATE INDEX idx_parcels_parcel_number ON parcels (parcel_number);
CREATE INDEX idx_parcels_suburb ON parcels (suburb_township);
CREATE INDEX idx_ownership_current ON parcel_ownership (is_current) WHERE is_current = TRUE;
CREATE INDEX idx_owners_name ON owners (last_name, first_name);
CREATE INDEX idx_owners_company ON owners (company_name);
```

### Database Views for Common Queries

```sql
-- Current parcel ownership view
CREATE VIEW current_parcel_ownership AS
SELECT 
    p.parcel_id,
    p.parcel_number,
    p.stand_number,
    p.suburb_township,
    p.area_hectares,
    o.first_name,
    o.last_name,
    o.company_name,
    po.ownership_type,
    po.acquisition_date,
    lu.type_name as land_use,
    au.unit_name as administrative_unit
FROM parcels p
JOIN parcel_ownership po ON p.parcel_id = po.parcel_id AND po.is_current = TRUE
JOIN owners o ON po.owner_id = o.owner_id
LEFT JOIN land_use_types lu ON p.land_use_type_id = lu.type_id
LEFT JOIN administrative_units au ON p.administrative_unit_id = au.unit_id;
```

## Usage Examples

### Streamlit Web Interface
The application provides an intuitive web interface for cadastral data management:

#### **Dashboard Features**
- 📊 **Summary Statistics**: Total parcels, owners, and land area
- 🗺️ **Interactive Maps**: View parcels with Folium mapping
- 🔍 **Search Functions**: Find parcels by owner, location, or parcel number
- 📈 **Reports**: Generate ownership and land use reports
- 📝 **Data Entry**: Add new parcels, owners, and survey plans

#### **Main Application Sections**

1. **🏠 Home Dashboard**
   - Overview statistics and recent activity
   - Quick access to common functions

2. **🗺️ Map Viewer**
   - Interactive map showing all parcels
   - Filter by administrative unit or land use type
   - Click parcels for detailed information

3. **🔍 Search & Query**
   - Owner search with autocomplete
   - Advanced spatial queries
   - Parcel number lookup

4. **📊 Reports**
   - Ownership reports by area
   - Land use distribution charts
   - Survey plan status tracking

5. **⚙️ Data Management**
   - Import GeoJSON/Shapefile data
   - Add/edit parcels and owners
   - Update survey plans

### Code Examples

#### Basic Database Queries
```python
# Backend database operations
from cadastral_db import CadastralDB

db = CadastralDB()
parcels = db.get_parcels_by_owner("Jonathan Moyo")
print(f"Found {len(parcels)} parcels")
```

#### Streamlit Components
```python
# Streamlit interface example
import streamlit as st
import folium
from streamlit_folium import st_folium

# Owner search widget
owner_name = st.text_input("Search by Owner Name")
if owner_name:
    results = db.search_owners(owner_name)
    st.dataframe(results)

# Interactive map
map_data = db.get_parcels_for_map("Borrowdale")
m = folium.Map(location=[-17.8292, 31.0522], zoom_start=12)
for parcel in map_data:
    folium.Polygon(
        locations=parcel['coordinates'],
        popup=f"Parcel: {parcel['parcel_number']}"
    ).add_to(m)
st_folium(m, width=700, height=500)
```

## Sample Data

The project includes realistic sample data representing typical Zimbabwean land parcels:

### Geographic Areas
- **Harare**: Borrowdale, Msasa Industrial, Avondale
- **Bulawayo**: Suburbs and commercial areas  
- **Chitungwiza**: High-density residential stands
- **Rural Areas**: A1 and A2 farm allocations

### Parcel Types
- **Residential**: Stand sizes from 300m² to 4000m²
- **Commercial**: Central business district plots
- **Industrial**: Manufacturing and warehousing zones
- **Agricultural**: Small-scale (A1) and medium-scale (A2) farms


## Sample Use Cases

### Land Officer in Gweru
*"I need to identify all parcels owned by a single person for tax assessment purposes."*

**Solution**: Query returns comprehensive list with locations, areas, and current land use classifications.

### Urban Planner in Harare  
*"I need to find all residential stands within 500m of the proposed BRT route."*

**Solution**: Spatial buffer query identifies affected properties for consultation and compensation planning.

### Agricultural Extension Officer
*"I need to track A2 farm allocations in Mashonaland East for monitoring compliance."*

**Solution**: Filter queries by land use type and administrative boundary.

## Relevance to Zimbabwe

### Alignment with National Priorities
- Supports **land audit initiatives** by the Ministry of Lands
- Enables **improved land administration** for local councils
- Reduces **land disputes** through transparent record-keeping
- Facilitates **urban and rural planning** aligned with NDS1

### Expected Benefits
- **Faster processing** of land transactions
- **Reduced corruption** through transparent systems
- **Better planning** for infrastructure development
- **Improved tax collection** through accurate records


## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/new-functionality`)
3. Commit your changes (`git commit -am 'Add new functionality'`)
4. Push to the branch (`git push origin feature/new-functionality`)
5. Create a Pull Request

## Support

For questions or support:
- **Email**: [project-email]
- **Documentation**: See `/docs` folder
- **Issues**: Use GitHub Issues for bug reports

## License

This project is developed for educational and research purposes in support of Zimbabwe's land administration modernization efforts.

---

**Project Status**: 🚧 In Development  
**Last Updated**: October 2025  
**Version**: 1.0.0-beta

---

*This project aims to demonstrate how modern spatial database technologies can transform land administration in Zimbabwe, supporting transparency, efficiency, and good governance in land management.*