from datetime import datetime, date
from decimal import Decimal
from typing import Optional
from sqlalchemy import Column, Integer, String, DateTime, Date, Boolean, Numeric, Text, ForeignKey, CheckConstraint, Index
from sqlalchemy.orm import relationship
from geoalchemy2 import Geometry
from src.database.config import Base

class AdministrativeUnit(Base):
    __tablename__ = 'administrative_units'
    
    unit_id = Column(Integer, primary_key=True)
    unit_code = Column(String(20), unique=True, nullable=False)
    unit_name = Column(String(100), nullable=False)
    unit_type = Column(String(30), nullable=False)  # PROVINCE, DISTRICT, MUNICIPALITY, WARD
    parent_unit_id = Column(Integer, ForeignKey('administrative_units.unit_id'))
    geometry = Column(Geometry('MULTIPOLYGON', srid=32735))
    population = Column(Integer)
    area_km2 = Column(Numeric(10, 2))
    is_active = Column(Boolean, default=True)
    created_date = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    parent_unit = relationship("AdministrativeUnit", remote_side=[unit_id], backref="child_units")
    parcels = relationship("Parcel", back_populates="administrative_unit")
    __table_args__ = (
        Index('idx_admin_units_geom', 'geometry', postgresql_using='gist'),
        Index('idx_admin_units_name', 'unit_name'),
        Index('idx_admin_units_type', 'unit_type'),
    )

class LandUseType(Base):
    """Land use classification types"""
    __tablename__ = 'land_use_types'
    
    type_id = Column(Integer, primary_key=True)
    type_code = Column(String(10), unique=True, nullable=False)
    type_name = Column(String(100), nullable=False)
    category = Column(String(50))  # RESIDENTIAL, COMMERCIAL, AGRICULTURAL, etc.
    subcategory = Column(String(100))  # HIGH_DENSITY, A1_FARM, etc.
    description = Column(Text)
    is_active = Column(Boolean, default=True)
    
    # Relationships
    parcels = relationship("Parcel", back_populates="land_use_type")

class Surveyor(Base):
    """Professional surveyors registry"""
    __tablename__ = 'surveyors'
    
    surveyor_id = Column(Integer, primary_key=True)
    registration_number = Column(String(20), unique=True, nullable=False)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    company_name = Column(String(200))
    license_type = Column(String(50))  # LAND_SURVEYOR, MINE_SURVEYOR
    license_expiry_date = Column(Date)
    contact_phone = Column(String(20))
    contact_email = Column(String(100))
    physical_address = Column(Text)
    is_active = Column(Boolean, default=True)
    created_date = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    survey_plans = relationship("SurveyPlan", back_populates="surveyor")
    revision_histories = relationship("RevisionHistory", back_populates="surveyor")

class Owner(Base):
    __tablename__ = 'owners'
    
    owner_id = Column(Integer, primary_key=True)
    owner_type = Column(String(20), nullable=False)  # INDIVIDUAL, COMPANY, GOVERNMENT, TRUST
    first_name = Column(String(100))
    last_name = Column(String(100))
    company_name = Column(String(200))
    national_id = Column(String(20))  # Zimbabwean National ID
    company_registration = Column(String(50))  # Company registration number
    postal_address = Column(Text)
    physical_address = Column(Text)
    phone_number = Column(String(20))
    email = Column(String(100))
    nationality = Column(String(50), default='Zimbabwean')
    status = Column(String(20), default='ACTIVE')
    created_date = Column(DateTime, default=datetime.utcnow)
    
    # Constraints
    __table_args__ = (
        CheckConstraint(
            "(owner_type = 'INDIVIDUAL' AND first_name IS NOT NULL AND last_name IS NOT NULL) OR "
            "(owner_type != 'INDIVIDUAL' AND company_name IS NOT NULL)",
            name='owner_name_check'
        ),
        Index('idx_owner_last_name', 'last_name'),
        Index('idx_owner_company_name', 'company_name'),
    )
    
    # Relationships
    parcel_ownerships = relationship("ParcelOwnership", back_populates="owner")

class SurveyPlan(Base):
    """Survey plans and technical documentation"""
    __tablename__ = 'survey_plans'
    
    plan_id = Column(Integer, primary_key=True)
    plan_number = Column(String(50), unique=True, nullable=False)
    surveyor_id = Column(Integer, ForeignKey('surveyors.surveyor_id'))
    survey_date = Column(Date, nullable=False)
    survey_purpose = Column(String(100))  # SUBDIVISION, NEW_SURVEY, BOUNDARY_RECTIFICATION
    coordinate_system = Column(String(50), default='UTM35S')
    datum = Column(String(30), default='WGS84')
    scale_ratio = Column(String(20))  # e.g., "1:1000"
    approval_date = Column(Date)
    approval_authority = Column(String(100))  # e.g., "Surveyor General Zimbabwe"
    plan_file_path = Column(Text)  # Path to digital plan file
    notes = Column(Text)
    status = Column(String(20), default='DRAFT')  # DRAFT, APPROVED, SUPERSEDED
    created_date = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    surveyor = relationship("Surveyor", back_populates="survey_plans")
    parcels = relationship("Parcel", back_populates="survey_plan")

class SurveyPlanRevision(Base):
    """Versioning for survey plan revisions"""
    __tablename__ = 'survey_plan_revisions'
    
    revision_id = Column(Integer, primary_key=True)
    plan_id = Column(Integer, ForeignKey('survey_plans.plan_id'), nullable=False)
    revision_number = Column(Integer, nullable=False)
    change_summary = Column(Text)
    revised_by_surveyor_id = Column(Integer, ForeignKey('surveyors.surveyor_id'))
    revision_date = Column(DateTime, default=datetime.utcnow)
    notes = Column(Text)
    
    # Relationships
    plan = relationship("SurveyPlan")
    revised_by = relationship("Surveyor")
    
    __table_args__ = (
        Index('idx_survey_plan_revisions_plan', 'plan_id'),
    )

class Parcel(Base):
    """Land parcels - central entity"""
    __tablename__ = 'parcels'
    
    parcel_id = Column(Integer, primary_key=True)
    parcel_number = Column(String(50), unique=True, nullable=False)
    stand_number = Column(String(20))
    suburb_township = Column(String(100))
    administrative_unit_id = Column(Integer, ForeignKey('administrative_units.unit_id'))
    land_use_type_id = Column(Integer, ForeignKey('land_use_types.type_id'))
    area_hectares = Column(Numeric(10, 4), nullable=False)
    title_deed_number = Column(String(50))
    survey_plan_id = Column(Integer, ForeignKey('survey_plans.plan_id'))
    geometry = Column(Geometry('POLYGON', srid=32735), nullable=False)
    status = Column(String(20), default='ACTIVE')  # ACTIVE, SUBDIVIDED, CONSOLIDATED
    created_date = Column(DateTime, default=datetime.utcnow)
    updated_date = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Constraints
    __table_args__ = (
        CheckConstraint('area_hectares > 0', name='valid_area'),
        Index('idx_parcels_geom', 'geometry', postgresql_using='gist'),
        Index('idx_parcels_number', 'parcel_number'),
        Index('idx_parcels_status', 'status'),
    )
    
    # Relationships
    administrative_unit = relationship("AdministrativeUnit", back_populates="parcels")
    land_use_type = relationship("LandUseType", back_populates="parcels")
    survey_plan = relationship("SurveyPlan", back_populates="parcels")
    parcel_ownerships = relationship("ParcelOwnership", back_populates="parcel")
    revision_histories = relationship("RevisionHistory", back_populates="parcel")

class ParcelOwnership(Base):
    """Current and historical parcel ownership"""
    __tablename__ = 'parcel_ownership'
    
    ownership_id = Column(Integer, primary_key=True)
    parcel_id = Column(Integer, ForeignKey('parcels.parcel_id'))
    owner_id = Column(Integer, ForeignKey('owners.owner_id'))
    ownership_type = Column(String(30), default='SOLE')  # SOLE, JOINT, TRUST, LEASE
    ownership_percentage = Column(Numeric(5, 2), default=Decimal('100.00'))
    acquisition_date = Column(Date, nullable=False)
    acquisition_method = Column(String(50))  # PURCHASE, INHERITANCE, ALLOCATION, GIFT
    acquisition_value = Column(Numeric(15, 2))  # In ZWL
    transfer_date = Column(Date)
    is_current = Column(Boolean, default=True)
    notes = Column(Text)
    created_date = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    parcel = relationship("Parcel", back_populates="parcel_ownerships")
    owner = relationship("Owner", back_populates="parcel_ownerships")

class RevisionHistory(Base):
    """Change tracking for parcels"""
    __tablename__ = 'revision_history'
    
    revision_id = Column(Integer, primary_key=True)
    parcel_id = Column(Integer, ForeignKey('parcels.parcel_id'))
    revision_type = Column(String(50), nullable=False)  # BOUNDARY_CHANGE, SUBDIVISION, CONSOLIDATION
    previous_geometry = Column(Geometry('POLYGON', srid=32735))
    new_geometry = Column(Geometry('POLYGON', srid=32735))
    previous_area = Column(Numeric(10, 4))
    new_area = Column(Numeric(10, 4))
    revision_reason = Column(Text)
    surveyor_id = Column(Integer, ForeignKey('surveyors.surveyor_id'))
    approval_date = Column(Date)
    approved_by = Column(String(100))
    revision_date = Column(DateTime, default=datetime.utcnow)
    notes = Column(Text)
    
    # Relationships
    parcel = relationship("Parcel", back_populates="revision_histories")
    surveyor = relationship("Surveyor", back_populates="revision_histories")