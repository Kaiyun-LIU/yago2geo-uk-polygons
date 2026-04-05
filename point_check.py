from pathlib import Path
import re

import geopandas as gpd
import pandas as pd
from shapely.geometry import Point


BASE_DIR = Path(__file__).resolve().parent
POINTS_FILE = BASE_DIR / "points.xlsx"
POLYGONS_FILE = BASE_DIR / "p3.shp"
OUTPUT_FILE = BASE_DIR / "validated_points.xlsx"


def normalize_id(value):
    digits = re.sub(r"\D", "", str(value))
    return digits or ""


def main():
    df_points = pd.read_excel(POINTS_FILE)
    polygons_gdf = gpd.read_file(POLYGONS_FILE)

    required_columns = {"ID", "longitude", "latitude"}
    missing_columns = required_columns - set(df_points.columns)
    if missing_columns:
        missing_str = ", ".join(sorted(missing_columns))
        raise ValueError(f"Missing columns in points file: {missing_str}")

    df_points["longitude"] = df_points["longitude"].astype(float)
    df_points["latitude"] = df_points["latitude"].astype(float)
    df_points["normalized_id"] = df_points["ID"].apply(normalize_id)
    polygons_gdf["normalized_id"] = polygons_gdf["id"].apply(normalize_id)

    polygon_map = polygons_gdf.drop_duplicates("normalized_id").set_index("normalized_id")

    results = []
    for _, point_row in df_points.iterrows():
        point = Point(point_row["longitude"], point_row["latitude"])
        normalized_id = point_row["normalized_id"]

        if normalized_id in polygon_map.index:
            polygon = polygon_map.loc[normalized_id, "geometry"]
            is_inside = point.within(polygon)
        else:
            is_inside = False

        results.append(is_inside)

    df_points["is_point_in_polygon"] = results
    df_points.to_excel(OUTPUT_FILE, index=False)


if __name__ == "__main__":
    main()
