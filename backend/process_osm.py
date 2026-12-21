
import osmnx as ox
import geopandas as gpd

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

osm_file = BASE_DIR / "data" / "map1.osm"
output_dir = BASE_DIR / "output"
output_dir.mkdir(exist_ok=True)

# Output files
campus_file = output_dir / "vnit_boundary.geojson"
study_file = output_dir / "study_area.geojson"
output_file = output_dir / "campus.geojson"

# VNIT campus search
PLACE = "Visvesvaraya National Institute of Technology, Nagpur, India"

# Tags
tags = {
    "building": True,
    "highway": True,
    "amenity": True,
    "leisure": True,
    "natural": True,
    "landuse": True,
    "barrier": True,
    "man_made": True
}

print("Step 1: Fetching VNIT campus boundary...")

# Requires internet connection
campus = ox.geocode_to_gdf(PLACE)

if campus.empty:
    raise ValueError("VNIT boundary not found!")

# Check actual campus geometry
campus = campus.to_crs(epsg=32644)

if not campus.geometry.iloc[0].geom_type in [
    "Polygon", "MultiPolygon"
]:
    raise ValueError(
        "OSM returned a point instead of campus boundary. "
        "A verified campus polygon is required."
    )

campus = campus[["geometry"]].dissolve()

campus.to_crs(epsg=4326).to_file(
    campus_file,
    driver="GeoJSON"
)

print("Campus boundary retrieved.")

print("Step 2: Creating 2 km buffer...")

# 2000 metres outside campus boundary
buffered = campus.copy()
buffered["geometry"] = buffered.geometry.buffer(2000)

study_area = gpd.GeoDataFrame(
    geometry=buffered.geometry,
    crs="EPSG:32644"
)

study_area.to_crs(epsg=4326).to_file(
    study_file,
    driver="GeoJSON"
)

print("2 km buffer created.")


print("Step 3: Downloading complete OSM data...")

# Study area polygon in WGS84
study_wgs84 = study_area.to_crs(epsg=4326)
polygon = study_wgs84.geometry.iloc[0]

# Use the Overpass server that passed our tests
ox.settings.overpass_url = (
    "https://maps.mail.ru/osm/tools/overpass/api"
)

ox.settings.requests_timeout = 300

tags = {
    "building": True,
    "highway": True,
    "amenity": True,
    "leisure": True,
    "natural": True,
    "landuse": True,
    "barrier": True,
    "man_made": True
}

print("Using tested Overpass server...")
print("Downloading VNIT + 2 km study area...")
print("Please wait. Large queries may take time.")

try:
    gdf = ox.features_from_polygon(
        polygon,
        tags=tags
    )

    if gdf.empty:
        raise RuntimeError("No OSM features received!")

    print("\nDownload successful!")
    print("Total downloaded features:", len(gdf))

except Exception as e:
    print("\nDownload failed!")
    print("Error:", repr(e))
    raise

# Save raw downloaded data

# Save raw downloaded data
raw_file = output_dir / "complete_osm.geojson"

print("\nSaving raw OSM data...")

gdf = gdf.to_crs(epsg=4326)

gdf.to_file(
    raw_file,
    driver="GeoJSON"
)

print("Raw data saved:", raw_file)

# Step 4: Clip data to exact study area
print("\nStep 4: Clipping downloaded features...")

gdf_metric = gdf.to_crs(epsg=32644)

clipped = gpd.clip(
    gdf_metric,
    study_area
)

clipped = clipped.to_crs(epsg=4326)

# Save final dataset
clipped.to_file(
    output_file,
    driver="GeoJSON"
)

print("\n===== DOWNLOAD COMPLETED =====")
print("Raw features:", len(gdf))
print("Final clipped features:", len(clipped))
print("Geometry types:")
print(clipped.geometry.geom_type.value_counts())

print("\nSaved files:")
print("1. complete_osm.geojson")
print("2. campus.geojson")
print("3. study_area.geojson")
