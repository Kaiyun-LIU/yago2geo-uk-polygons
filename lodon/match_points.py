from pathlib import Path
import re

import geopandas as gpd


BASE_DIR = Path(__file__).resolve().parent
POLYGONS_FILE = BASE_DIR / "output files" / "LondonBorough.shp"
POINTS_FILE = BASE_DIR / "input files" / "points.geojson"
OUTPUT_FILE = BASE_DIR / "output files" / "london_points.shp"


polygons_gdf = gpd.read_file(POLYGONS_FILE)
points_gdf = gpd.read_file(POINTS_FILE)
points_gdf = points_gdf.rename(columns={"distance (km)": "distance"})


def clean_id(id_str):
    return re.sub(r"\D", "", str(id_str))


polygons_gdf["id"] = polygons_gdf["id"].apply(clean_id).astype(str)
points_gdf["ID"] = points_gdf["ID"].apply(lambda x: int(float(x))).astype(str)
matching_points = points_gdf[points_gdf["ID"].isin(polygons_gdf["id"])]
matching_points.to_file(OUTPUT_FILE, driver="ESRI Shapefile")
