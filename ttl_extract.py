from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent


def process_file(input_file_path, output_file_path):
    with open(input_file_path, 'r', encoding='utf-8') as infile, \
          open(output_file_path, 'w', encoding='utf-8') as outfile:
        for line in infile:
            parts = line.strip().split('(POLYGON|MULTIPOLYGON)')
            ix=0
            l=len(parts)
            for part in parts:
                if ix==0 and l>1:
                    outfile.write(part+"(POLYGON|MULTIPOLYGON)" + '\n')
                else:
                    outfile.write(part + '\n')
                ix+=1

input_file_path = BASE_DIR / "OS_extended.ttl"
output_file_path = BASE_DIR / "output.txt"


process_file(input_file_path, output_file_path)

print(f"Processed file saved to {output_file_path}")


import re

def extract_content(file_path):
    start_pattern = re.compile(r"<http://yago-knowledge.org")
    end_pattern = re.compile(r"(POLYGON|MULTIPOLYGON)")
    
    extracted_contents = []
    buffer = []
    inside_tag = False
    
    with open(file_path, "r", encoding="utf-8") as file:
        for line in file:
            if not inside_tag and start_pattern.search(line):
                inside_tag = True
                buffer.append(line)
            elif inside_tag:
                buffer.append(line)
                if end_pattern.search(line):
                    extracted_contents.append("".join(buffer))
                    buffer = []
                    inside_tag = False

    return extracted_contents

file_path = BASE_DIR / "output.txt"
extracted_content = extract_content(file_path)


import json
import geopandas as gpd
from shapely.geometry import Point, LineString, Polygon,MultiPolygon
import rdflib


g = rdflib.Graph()
g.parse(BASE_DIR / "OS_extended.ttl", format="ttl")

polygons = []

def getid(geometry_id):
    query = f"""
    SELECT ?o WHERE {{
        <http://kr.di.uoa.gr/yago2geo/resource/Geometry_OS_{geometry_id}> 
        <http://www.opengis.net/ont/geosparql#asWKT> ?o .
    }}
    """
    return query

def getpy(idx):
    query=getid(idx)
    results = g.query(query)
    
    for row in results:
        wkt_str=str(row[0])
        if "MULTIPOLYGON" in wkt_str:
            # 处理 MultiPolygon
            multipoly_wkt = wkt_str.split("MULTIPOLYGON ((")[1].split("))")[0]
            multipoly_wkt = multipoly_wkt.replace(')', '').replace('(', '')
            polygons = []
            for poly_wkt in multipoly_wkt.split("), ("):
                coords = [tuple(map(float, coord.split())) for coord in poly_wkt.split(",")]
                polygons.append(Polygon(coords))
            py = MultiPolygon(polygons)
        else:
            poly_wkt = wkt_str.split("POLYGON ((")[1].split("))")[0]
            poly_wkt = poly_wkt.replace(')', '').replace('(', '')
            coords = [tuple(map(float, coord.split())) for coord in poly_wkt.split(",")]
            py = Polygon(coords)
        
        
    return (py,coords)


Types=[]
IDS=[]
Names=[]
Polygons=[]
dataG=[]
for ex in extracted_content:
    pattern = r"/OS_(.*?)>"
    type0 = re.findall(pattern, ex)
    
    pattern = r"hasOS_ID>(.*?);"
    id0 = re.findall(pattern, ex,re.DOTALL)
    
    pattern = r"hasOS_Name>(.*?);"
    name0 = re.findall(pattern, ex,re.DOTALL)
    
    G0=[]
    datag=[]
    for id_0 in id0:
        id_0 =id_0.replace(' ', '').replace('\n', '').replace('\t', '').strip('"')
        (g0,co)=getpy(id_0)
        G0.append(g0)
        datag.append(co)
    
    
    Types=Types+type0
    IDS=IDS+id0
    Names=Names+name0
    Polygons=Polygons+G0
    dataG=dataG+datag
    

gdf = gpd.GeoDataFrame(geometry=Polygons,crs="EPSG:4326")

gdf['name'] = Names
gdf['id'] = IDS
gdf['type'] = Types
gdf['lon'] = gdf.centroid.x
gdf['lat'] = gdf.centroid.y
gdf.to_file(BASE_DIR / "p3.shp")
gdf.to_file(BASE_DIR / "p3.geojson", driver="GeoJSON")

