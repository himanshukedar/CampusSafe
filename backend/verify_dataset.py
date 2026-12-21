
import geopandas as gpd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
OUTPUT = BASE_DIR / "output"

campus = gpd.read_file(OUTPUT / "vnit_boundary.geojson")
study = gpd.read_file(OUTPUT / "study_area.geojson")
raw = gpd.read_file(OUTPUT / "complete_osm.geojson")
clipped = gpd.read_file(OUTPUT / "campus.geojson")

print("\n===== DATASET VERIFICATION =====")

# 1. Feature counts
print("\n1. FEATURE COUNTS")
print("Raw:", len(raw))
print("Clipped:", len(clipped))

# 2. Missing geometries
print("\n2. MISSING GEOMETRIES")
print("Raw:", raw.geometry.isna().sum())
print("Clipped:", clipped.geometry.isna().sum())

# 3. Geometry types
print("\n3. GEOMETRY TYPES")
print(clipped.geometry.geom_type.value_counts())

# 4. Study area and campus size
campus_m = campus.to_crs(epsg=32644)
study_m = study.to_crs(epsg=32644)

print("\n4. AREA")
print("Campus area:", round(campus_m.geometry.area.sum() / 1e6, 3), "km²")
print("Study area:", round(study_m.geometry.area.sum() / 1e6, 3), "km²")

# 5. Highway categories
print("\n5. HIGHWAY TYPES")

if "highway" in clipped.columns:
    print(clipped["highway"].value_counts(dropna=False))
else:
    print("Highway column missing!")

# 6. Geometry bounds
print("\n6. GEOGRAPHIC BOUNDS")
print("Study area bounds:", study.total_bounds)
print("Clipped data bounds:", clipped.total_bounds)

# 7. Features outside study area after clipping
clipped_m = clipped.to_crs(epsg=32644)
study_polygon = study_m.geometry.union_all()

outside = ~clipped_m.geometry.within(study_polygon)

print("\n7. OUTSIDE FEATURES")
print("Features not fully within study area:", outside.sum())

print("\n===== VERIFICATION COMPLETED =====")

print("\n8. CLIPPING ACCURACY CHECK")

# Calculate portions outside study boundary
outside_parts = clipped_m.geometry.difference(study_polygon)

outside_area = outside_parts.area.sum()

# Count features with actual outside area
outside_area_count = (
    outside_parts.area > 0.01
).sum()

print("Features touching/outside boundary:", outside.sum())

print(
    "Features with outside area:",
    outside_area_count
)

print(
    "Total outside area:",
    round(outside_area, 4),
    "square metres"
)

# Check whether all geometries intersect study area
intersects = clipped_m.geometry.intersects(study_polygon)

print(
    "Features intersecting study area:",
    intersects.sum()
)
