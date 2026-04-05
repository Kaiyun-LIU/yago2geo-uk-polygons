from pathlib import Path
import re

import geopandas as gpd


BASE_DIR = Path(__file__).resolve().parent
INPUT_DIR = BASE_DIR / "input files"
OUTPUT_DIR = BASE_DIR / "output files" / "False points and polygons"

POLYGONS_FILE = INPUT_DIR / "polygons.geojson"
POINTS_FILE = INPUT_DIR / "False point.geojson"
OUTPUT_FILE = OUTPUT_DIR / "matching_polygons.shp"


polygons_gdf = gpd.read_file(POLYGONS_FILE)
points_gdf = gpd.read_file(POINTS_FILE)


def clean_id(id_str):
    return re.sub(r"\D", "", str(id_str))


OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
polygons_gdf["id"] = polygons_gdf["id"].apply(clean_id).astype(str)
points_gdf["id"] = points_gdf["id"].apply(lambda x: int(float(x))).astype(str)
matching_polygons = polygons_gdf[polygons_gdf["id"].isin(points_gdf["id"])]
matching_polygons.to_file(OUTPUT_FILE)
