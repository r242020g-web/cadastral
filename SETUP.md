# Zimbabwe Cadastral Database System - Setup Guide

## Prerequisites

### System Requirements
- **Python**: 3.8 or higher
- **PostgreSQL**: 12 or higher with PostGIS extension
- **Operating System**: Linux, macOS, or Windows

### PostgreSQL with PostGIS Setup

#### Ubuntu/Debian:
```bash
sudo apt update
sudo apt install postgresql postgresql-contrib postgis postgresql-12-postgis-3
sudo systemctl start postgresql
sudo systemctl enable postgresql
```

#### CentOS/RHEL:
```bash
sudo yum install postgresql-server postgresql-contrib postgis
sudo postgresql-setup initdb
sudo systemctl start postgresql
sudo systemctl enable postgresql
```

#### macOS (with Homebrew):
```bash
brew install postgresql postgis
brew services start postgresql
```

#### Windows:
Download and install PostgreSQL with PostGIS from [postgresql.org](https://www.postgresql.org/download/)

## Installation Steps

### 1. Clone the Repository
```bash
git clone [repository-url]
cd cadastraldb
```

### 2. Set up Python Environment
```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
# On Linux/macOS:
source venv/bin/activate
# On Windows:
# venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Database Setup

#### Create PostgreSQL Database
```bash
# Switch to postgres user
sudo -u postgres psql

# Create database and user
CREATE DATABASE cadastral_db;
CREATE USER cadastral_user WITH ENCRYPTED PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE cadastral_db TO cadastral_user;

# Enable PostGIS extension
\c cadastral_db
CREATE EXTENSION postgis;
\q
```

### 4. Environment Configuration
```bash
# Copy environment template
cp .env.example .env

# Edit the .env file with your database credentials
nano .env
```

Update the following variables in `.env`:
```bash
DB_HOST=localhost
DB_PORT=5432
DB_NAME=cadastral_db
DB_USER=cadastral_user
DB_PASSWORD=your_password
```

### Using a managed Postgres provider (Neon/Heroku/etc.)

If you use a managed Postgres provider (for example Neon), it's easiest and most reliable to set a full `DATABASE_URL` environment variable. Example (do NOT commit real credentials):

```bash
DATABASE_URL=postgresql://neondb_owner:REPLACE_WITH_PASSWORD@ep-small-bonus-.../neondb?sslmode=require&channel_binding=require
```

The application will use `DATABASE_URL` verbatim when present. As a fallback it will construct a connection URL from the `DB_*` variables. If you rely on the `DB_*` pieces, make sure to also set the SSL/query options so the constructed URL includes them:

```bash
DB_SSLMODE=require
DB_CHANNEL_BINDING=require
```

Notes:
- For local development you can use `DB_*` variables and skip SSL. For production or managed DBs, prefer `DATABASE_URL` or include the SSL options above.
- Keep `.env` out of version control. Use secret managers or environment configuration in production.

### 5. Initialize Database Schema
```bash
# Run the Streamlit application
streamlit run app.py

# Navigate to "System Setup" page in the web interface
# Click "Test Database Connection" to verify connectivity
# Click "Initialize Database" to create tables
```

### 6. Load Sample Data (Optional)
```bash
# Generate sample data
python src/utils/sample_data.py

# The application will include functionality to load this data
```

## Running the Application

### Development Mode
```bash
# Activate virtual environment
source venv/bin/activate

# Start Streamlit application
streamlit run app.py
```

### Production Deployment

#### Using Docker (Recommended)
```bash
# Build Docker image
docker build -t cadastral-db .

# Run container
docker run -p 8501:8501 --env-file .env cadastral-db
```

#### Using systemd service
```bash
# Create service file
sudo nano /etc/systemd/system/cadastral-db.service

# Add service configuration:
[Unit]
Description=Zimbabwe Cadastral Database System
After=network.target

[Service]
Type=simple
User=your_user
WorkingDirectory=/path/to/cadastraldb
Environment=PATH=/path/to/cadastraldb/venv/bin
ExecStart=/path/to/cadastraldb/venv/bin/streamlit run app.py
Restart=always

[Install]
WantedBy=multi-user.target

# Enable and start service
sudo systemctl enable cadastral-db
sudo systemctl start cadastral-db
```

## Application Access

### Web Interface
- **URL**: http://localhost:8501
- **Default Port**: 8501

### Features Available
1. **📊 Dashboard** - Overview statistics and metrics
2. **🗺️ Map Viewer** - Interactive mapping interface
3. **🔍 Search & Query** - Owner and parcel search functionality
4. **📊 Reports** - Data analysis and export capabilities
5. **⚙️ Data Management** - Import/export and CRUD operations
6. **🔧 System Setup** - Configuration and initialization

## Database Schema

The system uses the following core tables:
- `parcels` - Land parcel registry
- `owners` - Property ownership information
- `parcel_ownership` - Ownership relationships
- `survey_plans` - Technical survey documentation
- `surveyors` - Professional surveyor registry
- `land_use_types` - Land classification types
- `administrative_units` - Government boundaries
- `revision_history` - Change tracking

## Troubleshooting

### Common Issues

#### Database Connection Failed
```bash
# Check PostgreSQL service
sudo systemctl status postgresql

# Verify database exists
sudo -u postgres psql -l

# Test connection manually
psql -h localhost -U cadastral_user -d cadastral_db
```

#### PostGIS Extension Error
```bash
# Ensure PostGIS is installed
sudo apt install postgresql-12-postgis-3

# Add extension to database
sudo -u postgres psql -d cadastral_db -c "CREATE EXTENSION postgis;"
```

#### Python Package Issues
```bash
# Upgrade pip
pip install --upgrade pip

# Reinstall requirements
pip install --force-reinstall -r requirements.txt

# Check for system dependencies
sudo apt install libpq-dev python3-dev build-essential
```

#### Port Already in Use
```bash
# Check what's using port 8501
sudo lsof -i :8501

# Run on different port
streamlit run app.py --server.port 8502
```

## Data Import/Export

### Supported Formats
- **Import**: GeoJSON, Shapefile, CSV
- **Export**: CSV, Excel, GeoJSON, PDF reports

### Sample Data Structure
The application expects data in the following format:
```json
{
  "type": "FeatureCollection",
  "features": [
    {
      "type": "Feature",
      "properties": {
        "parcel_number": "HRE/001/2023",
        "owner_name": "John Doe",
        "area_hectares": 0.5,
        "land_use": "Residential"
      },
      "geometry": {
        "type": "Polygon",
        "coordinates": [...]
      }
    }
  ]
}
```

## Security Considerations

### Database Security
- Use strong passwords for database users
- Limit database access to application server only
- Enable SSL/TLS for database connections in production

### Application Security
- Change default passwords and secrets
- Use HTTPS in production deployment
- Implement proper user authentication for multi-user environments
- Regular security updates for dependencies

## Performance Optimization

### Database Optimization
```sql
-- Create spatial indexes
CREATE INDEX idx_parcels_geometry ON parcels USING GIST (geometry);
CREATE INDEX idx_parcels_parcel_number ON parcels (parcel_number);
CREATE INDEX idx_ownership_current ON parcel_ownership (is_current) WHERE is_current = TRUE;
```

### Application Optimization
- Use database connection pooling
- Implement caching for frequently accessed data
- Optimize spatial queries with appropriate projections
- Use appropriate zoom levels for map display

## Support and Documentation

### Getting Help
- Check the README.md for detailed documentation
- Review the database schema in the README
- Examine sample data formats
- Check application logs for error details

### Logging
Application logs are available in:
- Console output (development mode)
- `cadastral_app.log` file
- System journal (systemd deployment): `journalctl -u cadastral-db`