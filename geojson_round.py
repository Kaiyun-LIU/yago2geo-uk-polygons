import json
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
INPUT_FILE = BASE_DIR / "p3.geojson"
OUTPUT_FILE = BASE_DIR / "adjusted_p3.geojson"


def adjust_geojson_precision(geojson, lon_precision=15, lat_precision=13):
    """
    Adjusts the precision of longitude and latitude in a GeoJSON file.
    ...
    """
    def adjust_coords(coords):
        return [(round(x, lon_precision), round(y, lat_precision)) for x, y in coords]

    # Recursively process geometries
    def process_geometries(obj):
        if isinstance(obj, list):
            # Recursively process each item in the list
            return [process_geometries(item) for item in obj]
        elif isinstance(obj, dict):
            geometry_type = obj.get('type')
            if geometry_type in ['Point', 'LineString']:
                # Directly adjust coordinates for Point and LineString
                obj['coordinates'] = adjust_coords(obj['coordinates'])
            elif geometry_type == 'Polygon':
                # Process each ring in the polygon
                obj['coordinates'] = [process_geometries(ring) for ring in obj['coordinates']]
            elif geometry_type == 'MultiPolygon':
                # Process each polygon in the multipolygon
                obj['coordinates'] = [process_geometries(poly) for poly in obj['coordinates']]
            elif geometry_type == 'GeometryCollection':
                # Process each geometry in the collection
                obj['geometries'] = [process_geometries(geom) for geom in obj['geometries']]
            # Other types or non-geometry objects are returned as-is
            return obj
        else:
            return obj

    # Process the GeoJSON
    adjusted_geojson = process_geometries(geojson)
    return adjusted_geojson

# Load your GeoJSON file
with open(INPUT_FILE, "r", encoding="utf-8") as f:
    geojson_data = json.load(f)

# Adjust the coordinate precision
adjusted_geojson = adjust_geojson_precision(geojson_data, lon_precision=15, lat_precision=13)

# Save the adjusted GeoJSON back to a file
with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
    json.dump(adjusted_geojson, f)
