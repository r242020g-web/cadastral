from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import func, text
from sqlalchemy.exc import SQLAlchemyError
from geoalchemy2 import functions as geo_func
from geoalchemy2.elements import WKTElement
from src.database.config import get_db_session
from src.models.cadastral_models import (
    Parcel, Owner, ParcelOwnership, SurveyPlan, Surveyor,
    LandUseType, AdministrativeUnit, RevisionHistory, SurveyPlanRevision
)

class CadastralOperations:  
    def __init__(self):
        pass
    
    def get_session(self):
        return next(get_db_session())
    
    # PARCEL OPERATIONS
    def get_all_parcels(self, limit: int = 1000) -> List[Dict]:
        with self.get_session() as session:
            parcels = session.query(
                Parcel.parcel_id,
                Parcel.parcel_number,
                Parcel.stand_number,
                Parcel.suburb_township,
                Parcel.area_hectares,
                LandUseType.type_name.label('land_use'),
                AdministrativeUnit.unit_name.label('admin_unit')
            ).join(
                LandUseType, Parcel.land_use_type_id == LandUseType.type_id, isouter=True
            ).join(
                AdministrativeUnit, Parcel.administrative_unit_id == AdministrativeUnit.unit_id, isouter=True
            ).filter(
                Parcel.status == 'ACTIVE'
            ).limit(limit).all()
            
            return [dict(p._asdict()) for p in parcels]
    
    def get_parcel_by_id(self, parcel_id: int) -> Optional[Dict]:
        """Get detailed parcel information by ID"""
        with self.get_session() as session:
            parcel = session.query(Parcel).filter(Parcel.parcel_id == parcel_id).first()
            if not parcel:
                return None
                
            current_ownership = session.query(
                Owner.first_name,
                Owner.last_name,
                Owner.company_name,
                Owner.owner_type,
                ParcelOwnership.ownership_type,
                ParcelOwnership.acquisition_date
            ).join(
                ParcelOwnership, Owner.owner_id == ParcelOwnership.owner_id
            ).filter(
                ParcelOwnership.parcel_id == parcel_id,
                ParcelOwnership.is_current == True
            ).first()
            
            return {
                'parcel_id': parcel.parcel_id,
                'parcel_number': parcel.parcel_number,
                'stand_number': parcel.stand_number,
                'suburb_township': parcel.suburb_township,
                'area_hectares': float(parcel.area_hectares),
                'title_deed_number': parcel.title_deed_number,
                'status': parcel.status,
                'created_date': parcel.created_date,
                'owner_info': dict(current_ownership._asdict()) if current_ownership else None
            }
    
    def search_parcels_by_owner(self, search_term: str) -> List[Dict]:
        """Search parcels by owner name or company"""
        with self.get_session() as session:
            parcels = session.query(
                Parcel.parcel_id,
                Parcel.parcel_number,
                Parcel.stand_number,
                Parcel.suburb_township,
                Parcel.area_hectares,
                Owner.first_name,
                Owner.last_name,
                Owner.company_name,
                Owner.owner_type
            ).join(
                ParcelOwnership, Parcel.parcel_id == ParcelOwnership.parcel_id
            ).join(
                Owner, ParcelOwnership.owner_id == Owner.owner_id
            ).filter(
                ParcelOwnership.is_current == True,
                Parcel.status == 'ACTIVE'
            ).filter(
                func.concat(func.coalesce(Owner.first_name, ''), ' ', func.coalesce(Owner.last_name, '')).ilike(f'%{search_term}%') |
                Owner.company_name.ilike(f'%{search_term}%')
            ).all()
            
            return [dict(p._asdict()) for p in parcels]
    
    def get_parcels_by_area(self, suburb_township: str) -> List[Dict]:
        """Get parcels by suburb/township"""
        with self.get_session() as session:
            parcels = session.query(
                Parcel.parcel_id,
                Parcel.parcel_number,
                Parcel.stand_number,
                Parcel.area_hectares,
                LandUseType.type_name.label('land_use')
            ).join(
                LandUseType, Parcel.land_use_type_id == LandUseType.type_id, isouter=True
            ).filter(
                Parcel.suburb_township.ilike(f'%{suburb_township}%'),
                Parcel.status == 'ACTIVE'
            ).all()
            
            return [dict(p._asdict()) for p in parcels]
    
    # OWNER OPERATIONS
    def get_all_owners(self, limit: int = 1000) -> List[Dict]:
        """Get all active owners"""
        with self.get_session() as session:
            owners = session.query(Owner).filter(Owner.status == 'ACTIVE').limit(limit).all()
            
            return [{
                'owner_id': owner.owner_id,
                'owner_type': owner.owner_type,
                'full_name': f"{owner.first_name} {owner.last_name}" if owner.first_name else owner.company_name,
                'national_id': owner.national_id,
                'phone_number': owner.phone_number,
                'email': owner.email
            } for owner in owners]
    
    def create_owner(self, owner_data: Dict) -> int:
        """Create new owner"""
        with self.get_session() as session:
            owner = Owner(**owner_data)
            session.add(owner)
            session.commit()
            return owner.owner_id

    # LOOKUPS CREATE
    def create_land_use_type(self, type_data: Dict) -> int:
        with self.get_session() as session:
            lut = LandUseType(**type_data)
            session.add(lut)
            session.commit()
            return lut.type_id

    def create_administrative_unit(self, unit_data: Dict) -> int:
        with self.get_session() as session:
            geom_wkt = unit_data.pop('geometry_wkt', None)
            au = AdministrativeUnit(**unit_data)
            if geom_wkt:
                au.geometry = WKTElement(geom_wkt, srid=32735)
            session.add(au)
            session.commit()
            return au.unit_id

    # SURVEYOR & SURVEY PLAN CREATE
    def get_surveyors(self, limit: int = 1000) -> List[Dict]:
        with self.get_session() as session:
            surveyors = session.query(Surveyor).filter(Surveyor.is_active == True).limit(limit).all()
            return [{
                'surveyor_id': s.surveyor_id,
                'name': f"{s.first_name} {s.last_name}",
                'registration_number': s.registration_number,
            } for s in surveyors]

    def create_surveyor(self, surveyor_data: Dict) -> int:
        with self.get_session() as session:
            s = Surveyor(**surveyor_data)
            session.add(s)
            session.commit()
            return s.surveyor_id

    def create_survey_plan(self, plan_data: Dict) -> int:
        with self.get_session() as session:
            sp = SurveyPlan(**plan_data)
            session.add(sp)
            session.commit()
            return sp.plan_id

    # PARCEL CREATE
    def create_parcel(self, parcel_data: Dict) -> int:
        """
        Create a parcel. parcel_data must include 'geometry_wkt' in EPSG:32735 or 'geometry_wkt_4326' in EPSG:4326.
        Area will be auto-calculated by DB trigger.
        """
        geom_wkt = parcel_data.pop('geometry_wkt', None)
        geom_wkt_4326 = parcel_data.pop('geometry_wkt_4326', None)
        if not geom_wkt and not geom_wkt_4326:
            raise ValueError("geometry_wkt (EPSG:32735) or geometry_wkt_4326 (EPSG:4326) is required")
        with self.get_session() as session:
            parcel = Parcel(**parcel_data)
            if geom_wkt:
                parcel.geometry = WKTElement(geom_wkt, srid=32735)
            else:
                # Transform from WGS84 (4326) to UTM 35S (32735) in DB, then assign as WKT
                w = (geom_wkt_4326 or "").strip()
                wu = w.upper()
                if not ("(" in wu and (wu.startswith("POLYGON") or wu.startswith("MULTIPOLYGON") or wu.startswith("LINESTRING") or wu.startswith("POINT") or wu.startswith("GEOMETRYCOLLECTION") or wu.startswith("SRID="))):
                    raise ValueError("Invalid WKT for EPSG:4326. Provide text like POLYGON((lon lat, ...)). If you want to enter coordinate pairs, use the 'Coordinate list' inputs instead.")
                try:
                    row = session.execute(
                        text("SELECT ST_AsText(ST_Transform(ST_GeomFromText(:wkt, 4326), 32735)) AS wkt"),
                        {"wkt": w}
                    ).first()
                except SQLAlchemyError as e:
                    raise ValueError(f"Geometry transform failed: {e}")
                transformed_wkt = row.wkt if row else None
                if not transformed_wkt:
                    raise ValueError("Failed to transform geometry from EPSG:4326 to EPSG:32735")
                parcel.geometry = WKTElement(transformed_wkt, srid=32735)
            session.add(parcel)
            session.commit()
            return parcel.parcel_id
    
    # OWNERSHIP CREATE
    def create_parcel_ownership(self, ownership_data: Dict) -> int:
        with self.get_session() as session:
            po = ParcelOwnership(**ownership_data)
            if ownership_data.get('is_current'):
                # mark previous current ownerships as not current for this parcel
                session.query(ParcelOwnership).filter(
                    ParcelOwnership.parcel_id == po.parcel_id,
                    ParcelOwnership.is_current == True
                ).update({ParcelOwnership.is_current: False})
                po.is_current = True
            session.add(po)
            session.commit()
            return po.ownership_id
    
    # SURVEY OPERATIONS
    def get_survey_plans(self, limit: int = 100) -> List[Dict]:
        """Get survey plans with surveyor information"""
        with self.get_session() as session:
            plans = session.query(
                SurveyPlan.plan_id,
                SurveyPlan.plan_number,
                SurveyPlan.survey_date,
                SurveyPlan.survey_purpose,
                SurveyPlan.status,
                Surveyor.first_name,
                Surveyor.last_name,
                Surveyor.company_name
            ).join(
                Surveyor, SurveyPlan.surveyor_id == Surveyor.surveyor_id, isouter=True
            ).limit(limit).all()
            
            return [dict(p._asdict()) for p in plans]
    
    # STATISTICS AND REPORTS
    def get_database_statistics(self) -> Dict[str, Any]:
        """Get overall database statistics"""
        with self.get_session() as session:
            stats = {
                'total_parcels': session.query(Parcel).filter(Parcel.status == 'ACTIVE').count(),
                'total_owners': session.query(Owner).filter(Owner.status == 'ACTIVE').count(),
                'total_area_hectares': session.query(func.sum(Parcel.area_hectares)).filter(Parcel.status == 'ACTIVE').scalar() or 0,
                'total_survey_plans': session.query(SurveyPlan).count(),
                'active_surveyors': session.query(Surveyor).filter(Surveyor.is_active == True).count()
            }
            
            land_use_stats = session.query(
                LandUseType.type_name,
                func.count(Parcel.parcel_id).label('count'),
                func.sum(Parcel.area_hectares).label('total_area')
            ).join(
                Parcel, LandUseType.type_id == Parcel.land_use_type_id, isouter=True
            ).filter(
                Parcel.status == 'ACTIVE'
            ).group_by(LandUseType.type_name).all()
            
            stats['land_use_distribution'] = [dict(row._asdict()) for row in land_use_stats]
            
            return stats
    
    def get_ownership_report(self, area_filter: Optional[str] = None) -> List[Dict]:
        """Generate ownership report for an area"""
        with self.get_session() as session:
            query = session.query(
                Owner.first_name,
                Owner.last_name,
                Owner.company_name,
                Owner.owner_type,
                func.count(Parcel.parcel_id).label('parcel_count'),
                func.sum(Parcel.area_hectares).label('total_area')
            ).join(
                ParcelOwnership, Owner.owner_id == ParcelOwnership.owner_id
            ).join(
                Parcel, ParcelOwnership.parcel_id == Parcel.parcel_id
            ).filter(
                ParcelOwnership.is_current == True,
                Parcel.status == 'ACTIVE'
            )
            
            if area_filter:
                query = query.filter(Parcel.suburb_township.ilike(f'%{area_filter}%'))
            
            results = query.group_by(
                Owner.owner_id,
                Owner.first_name,
                Owner.last_name,
                Owner.company_name,
                Owner.owner_type
            ).order_by(func.sum(Parcel.area_hectares).desc()).all()
            
            return [dict(row._asdict()) for row in results]
    
    # SPATIAL QUERIES
    def get_parcels_within_distance(self, center_lat: float, center_lon: float, 
                                   distance_meters: int = 1000) -> List[Dict]:
        """Get parcels within specified distance of a point"""
        with self.get_session() as session:
            # Convert lat/lon to UTM for distance calculation
            point = func.ST_Transform(func.ST_SetSRID(func.ST_MakePoint(center_lon, center_lat), 4326), 32735)
            
            parcels = session.query(
                Parcel.parcel_id,
                Parcel.parcel_number,
                Parcel.stand_number,
                Parcel.suburb_township,
                Parcel.area_hectares,
                func.ST_Distance(Parcel.geometry, point).label('distance_meters')
            ).filter(
                func.ST_DWithin(Parcel.geometry, point, distance_meters),
                Parcel.status == 'ACTIVE'
            ).order_by(func.ST_Distance(Parcel.geometry, point)).all()
            
            return [dict(p._asdict()) for p in parcels]

    def get_parcels_within_distance_of_wkt(self, wkt: str, distance_meters: int = 200, input_srid: int = 4326) -> List[Dict]:
        with self.get_session() as session:
            geom = func.ST_Transform(func.ST_SetSRID(func.ST_GeomFromText(wkt), input_srid), 32735)
            parcels = session.query(
                Parcel.parcel_id,
                Parcel.parcel_number,
                Parcel.stand_number,
                Parcel.suburb_township,
                Parcel.area_hectares
            ).filter(
                func.ST_DWithin(Parcel.geometry, geom, distance_meters),
                Parcel.status == 'ACTIVE'
            ).all()
            return [dict(p._asdict()) for p in parcels]

    def get_parcels_within_distance_of_geojson(self, geojson: str, distance_meters: int = 200) -> List[Dict]:
        with self.get_session() as session:
            geom = func.ST_Transform(func.ST_SetSRID(func.ST_GeomFromGeoJSON(geojson), 4326), 32735)
            parcels = session.query(
                Parcel.parcel_id,
                Parcel.parcel_number,
                Parcel.stand_number,
                Parcel.suburb_township,
                Parcel.area_hectares
            ).filter(
                func.ST_DWithin(Parcel.geometry, geom, distance_meters),
                Parcel.status == 'ACTIVE'
            ).all()
            return [dict(p._asdict()) for p in parcels]
    
    # REFERENCE DATA
    def get_land_use_types(self) -> List[Dict]:
        """Get all active land use types"""
        with self.get_session() as session:
            types = session.query(LandUseType).filter(LandUseType.is_active == True).all()
            return [{
                'type_id': t.type_id,
                'type_code': t.type_code,
                'type_name': t.type_name,
                'category': t.category,
                'subcategory': t.subcategory
            } for t in types]
    
    def get_administrative_units(self) -> List[Dict]:
        """Get all administrative units"""
        with self.get_session() as session:
            units = session.query(AdministrativeUnit).filter(
                AdministrativeUnit.is_active == True
            ).order_by(AdministrativeUnit.unit_type, AdministrativeUnit.unit_name).all()
            
            return [{
                'unit_id': u.unit_id,
                'unit_code': u.unit_code,
                'unit_name': u.unit_name,
                'unit_type': u.unit_type,
                'parent_unit_id': u.parent_unit_id
            } for u in units]

    def search_parcels_by_owner_simple(self, owner_name: str) -> List[Dict]:
        with self.get_session() as session:
            res = session.execute(
                text("""
                    SELECT parcel_id, parcel_number, suburb_township, area_hectares, owner_id, owner_name
                    FROM v_parcel_current_owners
                    WHERE owner_name ILIKE :q
                """),
                {"q": f"%{owner_name}%"}
            )
            return [dict(row) for row in res.mappings().all()]

    def create_survey_plan_revision(self, plan_id: int, change_summary: str, revised_by_surveyor_id: Optional[int] = None, notes: Optional[str] = None) -> int:
        with self.get_session() as session:
            next_rev = (session.query(func.coalesce(func.max(SurveyPlanRevision.revision_number), 0))
                        .filter(SurveyPlanRevision.plan_id == plan_id)
                        .scalar() or 0) + 1
            rev = SurveyPlanRevision(
                plan_id=plan_id,
                revision_number=next_rev,
                change_summary=change_summary,
                revised_by_surveyor_id=revised_by_surveyor_id,
                notes=notes
            )
            session.add(rev)
            session.commit()
            return rev.revision_id

    def revise_parcel_geometry(self, parcel_id: int, new_geometry_wkt: str, revision_type: str, revision_reason: Optional[str] = None, surveyor_id: Optional[int] = None, approval_date: Optional[Any] = None) -> bool:
        with self.get_session() as session:
            parcel = session.query(Parcel).filter(Parcel.parcel_id == parcel_id).first()
            if not parcel:
                return False
            prev_geom = parcel.geometry
            prev_area = parcel.area_hectares
            parcel.geometry = WKTElement(new_geometry_wkt, srid=32735)
            session.add(RevisionHistory(
                parcel_id=parcel.parcel_id,
                revision_type=revision_type,
                previous_geometry=prev_geom,
                new_geometry=parcel.geometry,
                previous_area=prev_area,
                revision_reason=revision_reason,
                surveyor_id=surveyor_id,
                approval_date=approval_date
            ))
            session.commit()
            return True

# Global instance
cadastral_ops = CadastralOperations()