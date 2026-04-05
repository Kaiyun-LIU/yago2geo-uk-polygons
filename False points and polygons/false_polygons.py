from pathlib import Path
import re

import geopandas as gpd
import pandas as pd


BASE_DIR = Path(__file__).resolve().parent
INPUT_DIR = BASE_DIR / "input files"
OUTPUT_DIR = BASE_DIR / "output files" / "False points and polygons"

EXCEL_FILE = INPUT_DIR / "False points.xlsx"
POLYGONS_FILE = OUTPUT_DIR / "matching_polygons.shp"
OUTPUT_FILE = OUTPUT_DIR / "False_polygons.shp"


df_excel = pd.read_excel(EXCEL_FILE)
polygons_gdf = gpd.read_file(POLYGONS_FILE)

id_column_name = "id"


def clean_id(id_str):
    return re.sub(r"\D", "", str(id_str))


OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
polygons_gdf["id"] = polygons_gdf["id"].apply(clean_id).astype(str)
df_excel["id"] = df_excel["id"].apply(lambda x: int(float(x))).astype(str)
merged_gdf = polygons_gdf.merge(df_excel, on=id_column_name, how="left")
merged_gdf.to_file(OUTPUT_FILE)
