#!/usr/bin/env python3
import argparse
import sys
from pathlib import Path
import geopandas as gpd
from sqlalchemy.orm import sessionmaker
from sqlalchemy import select
from shapely.geometry import shape
from geoalchemy2.shape import from_shape
from src.database.config import db_connection
from src.models.cadastral_models import Parcel, LandUseType, AdministrativeUnit

def load_lookup_maps(session):
    lut = {t.type_code: t.type_id for t in session.query(LandUseType).all()}
    aut = {u.unit_code: u.unit_id for u in session.query(AdministrativeUnit).all()}
    return lut, aut

def main():
    p = argparse.ArgumentParser()
    p.add_argument("input", help="Path to GeoJSON or Shapefile")
    p.add_argument("--parcel-number-field", default="parcel_number")
    p.add_argument("--stand-number-field", default="stand_number")
    p.add_argument("--suburb-field", default="suburb_township")
    p.add_argument("--title-deed-field", default="title_deed_number")
    p.add_argument("--status-field", default="status")
    p.add_argument("--land-use-code-field", default="land_use_code")
    p.add_argument("--admin-unit-code-field", default="admin_unit_code")
    p.add_argument("--default-status", default="ACTIVE")
    p.add_argument("--input-crs", default=None)
    p.add_argument("--limit", type=int, default=None)
    args = p.parse_args()

    path = Path(args.input)
    if not path.exists():
        print(f"File not found: {path}")
        return 2

    gdf = gpd.read_file(path)
    if args.input_crs and gdf.crs is None:
        gdf = gdf.set_crs(args.input_crs)
    if gdf.crs is None:
        print("Input data has no CRS; specify --input-crs")
        return 2
    if gdf.crs.to_epsg() != 32735:
        gdf = gdf.to_crs(32735)

    if args.limit:
        gdf = gdf.head(args.limit)

    engine = db_connection.get_engine()
    Session = sessionmaker(bind=engine)
    s = Session()

    lut_map, au_map = load_lookup_maps(s)

    inserted = 0
    for _, row in gdf.iterrows():
        props = row
        pn = str(props.get(args.parcel_number_field) or f"IMP-{inserted+1}")
        sn = props.get(args.stand_number_field)
        suburb = props.get(args.suburb_field)
        tdn = props.get(args.title_deed_field)
        status = props.get(args.status_field) or args.default_status
        luc = props.get(args.land_use_code_field)
        auc = props.get(args.admin_unit_code_field)
        lut_id = lut_map.get(luc) if luc is not None else None
        au_id = au_map.get(auc) if auc is not None else None
        geom = from_shape(row.geometry, srid=32735)
        parcel = Parcel(
            parcel_number=pn,
            stand_number=sn,
            suburb_township=suburb,
            administrative_unit_id=au_id,
            land_use_type_id=lut_id,
            title_deed_number=tdn,
            geometry=geom,
            status=status
        )
        s.add(parcel)
        inserted += 1
        if inserted % 500 == 0:
            s.commit()
            print(f"Inserted {inserted}")
    s.commit()
    print(f"Inserted total {inserted}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
