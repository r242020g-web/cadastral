#!/usr/bin/env python3
import argparse
import json
from pathlib import Path
from sqlalchemy.orm import sessionmaker
from src.database.config import db_connection
from src.models.cadastral_models import LandUseType, AdministrativeUnit

def upsert_land_use_types(session, items):
    inserted = 0
    for it in items:
        code = it.get('code') or it.get('type_code')
        if not code:
            continue
        obj = session.query(LandUseType).filter(LandUseType.type_code == code).first()
        if not obj:
            obj = LandUseType(type_code=code)
        obj.type_name = it.get('name') or it.get('type_name')
        obj.category = it.get('category')
        obj.subcategory = it.get('subcategory')
        session.add(obj)
        inserted += 1
    session.commit()
    return inserted


def upsert_administrative_units(session, items):
    inserted = 0
    for it in items:
        code = it.get('unit_code')
        if not code:
            continue
        obj = session.query(AdministrativeUnit).filter(AdministrativeUnit.unit_code == code).first()
        if not obj:
            obj = AdministrativeUnit(unit_code=code)
        obj.unit_name = it.get('unit_name')
        obj.unit_type = it.get('unit_type')
        obj.parent_unit_id = it.get('parent_unit_id')
        obj.population = it.get('population')
        obj.area_km2 = it.get('area_km2')
        obj.is_active = True
        session.add(obj)
        inserted += 1
    session.commit()
    return inserted


def main():
    ap = argparse.ArgumentParser(description='Seed reference data into the database')
    ap.add_argument('--dir', default='data/sample', help='Directory containing JSON files from sample data export')
    args = ap.parse_args()

    base = Path(args.dir)
    if not base.exists():
        print(f"Directory not found: {base}")
        return 2

    engine = db_connection.get_engine()
    Session = sessionmaker(bind=engine)
    s = Session()

    # Land use types
    lut_path = base / 'land_use_types.json'
    if lut_path.exists():
        items = json.loads(lut_path.read_text(encoding='utf-8'))
        n = upsert_land_use_types(s, items)
        print(f"Upserted {n} land use types")
    else:
        print("No land_use_types.json found; skipping")

    # Administrative units
    au_path = base / 'administrative_units.json'
    if au_path.exists():
        items = json.loads(au_path.read_text(encoding='utf-8'))
        n = upsert_administrative_units(s, items)
        print(f"Upserted {n} administrative units")
    else:
        print("No administrative_units.json found; skipping")

    return 0

if __name__ == '__main__':
    raise SystemExit(main())
