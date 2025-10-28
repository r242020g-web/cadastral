#!/usr/bin/env python3
import sys
from pathlib import Path
import geopandas as gpd
from shapely import wkt
from src.utils.sample_data import generate_parcels


def main():
    out_dir = Path('data/sample')
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / 'parcels.geojson'

    parcels = generate_parcels(200)
    records = []
    geoms = []
    for p in parcels:
        geom = wkt.loads(p['geometry'])
        geoms.append(geom)
        rec = dict(p)
        rec.pop('geometry', None)
        records.append(rec)

    gdf = gpd.GeoDataFrame(records, geometry=geoms, crs='EPSG:4326')
    # Keep GeoJSON in 4326 for interoperability; importer will reproject to 32735
    gdf.to_file(out_path, driver='GeoJSON')
    print(f"Wrote {len(gdf)} features to {out_path}")
    return 0

if __name__ == '__main__':
    sys.exit(main())
