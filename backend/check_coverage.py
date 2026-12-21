
import geopandas as gpd
from pathlib import Path

BASE = Path(__file__).resolve().parent
OUT = BASE / "output"

campus = gpd.read_file(OUT / "vnit_boundary.geojson")
study = gpd.read_file(OUT / "study_area.geojson")
roads = gpd.read_file(OUT / "campus.geojson")

# Metric CRS
campus = campus.to_crs(epsg=32644)
study = study.to_crs(epsg=32644)
roads = roads.to_crs(epsg=32644)

print("\n===== COVERAGE VERIFICATION =====")

print("Campus area (sq km):",
      round(campus.geometry.area.sum() / 1e6, 3))

print("Study area (sq km):",
      round(study.geometry.area.sum() / 1e6, 3))

print("Study area bounds:")
print(study.total_bounds)

print("\nFinal feature count:", len(roads))

print("Road geometry types:")
print(roads.geometry.geom_type.value_counts())

# Count road features
if "highway" in roads.columns:
    print("\nHighway types:")
    print(roads["highway"].value_counts())

# Check how much of the study area
# is covered by the original OSM data
original = gpd.read_file(
    BASE / "data" / "map.osm"
)

print("\nOriginal OSM bounds:")
print(original.total_bounds)

print("\nStudy area bounds (WGS84):")
print(study.to_crs(4326).total_bounds)

print("\n===== CHECK COMPLETE =====")
