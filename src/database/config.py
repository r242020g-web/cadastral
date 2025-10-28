import os
import logging
from typing import Optional
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy.engine import Engine
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Database configuration
class DatabaseConfig:
    """Database configuration class"""
    
    def __init__(self):
        self._url = os.getenv('DATABASE_URL')
        self.host = os.getenv('DB_HOST', 'localhost')
        self.port = os.getenv('DB_PORT', '5432')
        self.database = os.getenv('DB_NAME', 'cadastral_db')
        self.username = os.getenv('DB_USER', 'postgres')
        self.password = os.getenv('DB_PASSWORD', 'password')
        
    @property
    def database_url(self) -> str:
        """Generate database URL.
        If DATABASE_URL is provided, use it verbatim (supports query params like sslmode, channel_binding, etc.).
        Otherwise construct from individual components.
        """
        if self._url:
            return self._url
        # Build URL from components and include optional SSL/query params if provided
        base = f"postgresql://{self.username}:{self.password}@{self.host}:{self.port}/{self.database}"

        # Collect optional query parameters (commonly required by managed Postgres services)
        params = []
        sslmode = os.getenv('DB_SSLMODE') or os.getenv('PGSSLMODE')
        if sslmode:
            params.append(f"sslmode={sslmode}")
        channel_binding = os.getenv('DB_CHANNEL_BINDING')
        if channel_binding:
            params.append(f"channel_binding={channel_binding}")

        if params:
            return base + "?" + "&".join(params)

        return base

# SQLAlchemy setup
Base = declarative_base()
config = DatabaseConfig()

# Import models after Base is defined to register tables
from src.models import cadastral_models  # noqa: E402,F401

class DatabaseConnection:
    """Database connection manager"""
    
    def __init__(self):
        self._engine: Optional[Engine] = None
        self._session_factory = None
        
    def get_engine(self) -> Engine:
        """Get or create database engine"""
        if self._engine is None:
            try:
                self._engine = create_engine(
                    config.database_url,
                    echo=os.getenv('DEBUG_MODE', 'False').lower() == 'true',
                    pool_size=5,
                    max_overflow=10,
                    pool_pre_ping=True
                )
                logging.info("Database engine created successfully")
            except Exception as e:
                logging.error(f"Failed to create database engine: {e}")
                raise
                
        return self._engine
    
    def get_session_factory(self):
        """Get session factory"""
        if self._session_factory is None:
            engine = self.get_engine()
            self._session_factory = sessionmaker(bind=engine)
        return self._session_factory
    
    def test_connection(self) -> bool:
        """Test database connection"""
        try:
            engine = self.get_engine()
            with engine.connect() as connection:
                connection.execute(text("SELECT 1"))
                logging.info("Database connection test successful")
                return True
        except Exception as e:
            logging.error(f"Database connection test failed: {e}")
            return False
    
    def create_tables(self):
        """Create all tables"""
        try:
            engine = self.get_engine()
            Base.metadata.create_all(engine)
            logging.info("Database tables created successfully")
        except Exception as e:
            logging.error(f"Failed to create tables: {e}")
            raise

# Global database connection instance
db_connection = DatabaseConnection()

def get_db_session():
    """Get database session"""
    session_factory = db_connection.get_session_factory()
    session = session_factory()
    try:
        yield session
    finally:
        session.close()

def init_database():
    """Initialize database and create tables"""
    try:
        # Test connection first
        if not db_connection.test_connection():
            raise Exception("Cannot connect to database")
        
        # Create PostGIS extension if not exists
        engine = db_connection.get_engine()
        with engine.connect() as connection:
            connection.execute(text("CREATE EXTENSION IF NOT EXISTS postgis;"))
            connection.commit()

        # Create tables
        db_connection.create_tables()

        # Create triggers and view
        with engine.connect() as connection:
            connection.execute(text(
                """
                CREATE OR REPLACE FUNCTION set_parcel_area_hectares() RETURNS trigger AS $$
                BEGIN
                    NEW.area_hectares := ROUND(
                        COALESCE(
                            ST_Area(ST_Transform(NEW.geometry, 32735)) / 10000.0,
                            0
                        )::numeric, 4
                    );
                    RETURN NEW;
                END;
                $$ LANGUAGE plpgsql;
                """
            ))
            connection.execute(text(
                """
                DO $$
                BEGIN
                    IF NOT EXISTS (
                        SELECT 1 FROM pg_trigger WHERE tgname = 'trg_parcels_set_area_ins'
                    ) THEN
                        CREATE TRIGGER trg_parcels_set_area_ins
                        BEFORE INSERT ON parcels
                        FOR EACH ROW
                        EXECUTE FUNCTION set_parcel_area_hectares();
                    END IF;
                END$$;
                """
            ))
            connection.execute(text(
                """
                DO $$
                BEGIN
                    IF NOT EXISTS (
                        SELECT 1 FROM pg_trigger WHERE tgname = 'trg_parcels_set_area_upd'
                    ) THEN
                        CREATE TRIGGER trg_parcels_set_area_upd
                        BEFORE UPDATE OF geometry ON parcels
                        FOR EACH ROW
                        EXECUTE FUNCTION set_parcel_area_hectares();
                    END IF;
                END$$;
                """
            ))
            connection.execute(text(
                """
                CREATE OR REPLACE VIEW v_parcel_current_owners AS
                SELECT p.parcel_id,
                       p.parcel_number,
                       p.suburb_township,
                       p.area_hectares,
                       o.owner_id,
                       COALESCE(NULLIF(TRIM(o.first_name || ' ' || o.last_name), ''), o.company_name) AS owner_name
                FROM parcels p
                JOIN parcel_ownership po ON po.parcel_id = p.parcel_id AND po.is_current = TRUE
                JOIN owners o ON o.owner_id = po.owner_id;
                """
            ))
            connection.commit()
            
        logging.info("Database initialized successfully")
        return True
        
    except Exception as e:
        logging.error(f"Database initialization failed: {e}")
        return False