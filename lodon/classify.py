from pathlib import Path

import geopandas as gpd


BASE_DIR = Path(__file__).resolve().parent
INPUT_FILE = BASE_DIR / "input files" / "polygons.geojson"
OUTPUT_DIR = BASE_DIR / "output files"


gdf = gpd.read_file(INPUT_FILE)

if "type" in gdf.columns:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    for type_name, group in gdf.groupby("type"):
        output_path = OUTPUT_DIR / f"{type_name}.shp"
        group.to_file(output_path, driver="ESRI Shapefile")
