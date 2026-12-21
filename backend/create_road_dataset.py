
import geopandas as gpd
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
INPUT = BASE_DIR / "output" / "campus.geojson"
OUTPUT = BASE_DIR / "output"

print("Reading verified OSM dataset...")

gdf = gpd.read_file(INPUT)

print("Total input features:", len(gdf))

# Keep only linear features having highway tags
road_types = ["LineString", "MultiLineString"]

roads = gdf[
    gdf.geometry.geom_type.isin(road_types)
    & gdf["highway"].notna()
].copy()

print("Linear highway features:", len(roads))

# Convert MultiLineString into individual LineStrings
roads = roads.explode(index_parts=False)
roads = roads[
    roads.geometry.geom_type == "LineString"
].copy()

# Extract OSM ID from index
roads = roads.reset_index()

if "id" in roads.columns:
    roads["osm_id"] = roads["id"]
else:
    roads["osm_id"] = roads.index

# Extract centroid coordinates
roads_metric = roads.to_crs(epsg=32644)
centroids = roads_metric.geometry.centroid.to_crs(epsg=4326)

roads["latitude"] = centroids.y
roads["longitude"] = centroids.x

# Required road infrastructure fields
columns = [
    "osm_id",
    "name",
    "highway",
    "lanes",
    "oneway",
    "surface",
    "lit",
    "sidewalk",
    "foot",
    "bicycle",
    "maxspeed",
    "width",
    "smoothness",
    "access",
    "bridge",
    "tunnel",
    "geometry",
    "latitude",
    "longitude"
]

# Keep only available columns
available = [c for c in columns if c in roads.columns]

dataset = roads[available].copy()

# Rename columns
dataset = dataset.rename(columns={
    "name": "road_name",
    "highway": "highway_type"
})

# Store geometry as WKT text in CSV
dataset["geometry"] = roads.geometry.to_wkt()

# Save CSV
csv_file = OUTPUT / "road_infrastructure.csv"

dataset.to_csv(csv_file, index=False)

# Generate summary
print("\n===== ROAD DATASET CREATED =====")
print("Total road/path segments:", len(dataset))
print("Unique OSM IDs:", dataset["osm_id"].nunique())

print("\nHighway categories:")
print(dataset["highway_type"].value_counts())

print("\nMissing values:")
print(dataset.isna().sum())

print("\nSaved:", csv_file)
