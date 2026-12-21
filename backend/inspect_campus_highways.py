
import geopandas as gpd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
OUTPUT = BASE_DIR / "output"

osm = gpd.read_file(
    OUTPUT / "complete_osm.geojson"
).to_crs("EPSG:32644")

boundary = gpd.read_file(
    OUTPUT / "vnit_boundary.geojson"
).to_crs("EPSG:32644")

campus = boundary.geometry.union_all()

paths = osm[
    osm.geometry.intersects(campus) &
    osm["highway"].notna()
].copy()

columns = [
    col for col in [
        "osmid", "name", "highway",
        "surface", "foot", "access",
        "service", "lit", "sidewalk"
    ]
    if col in paths.columns
]

print("===== CAMPUS HIGHWAY DETAILS =====")

print(paths[columns].to_string(index=False))

print("\n===== MISSING TAG SUMMARY =====")

for col in ["name", "surface", "foot",
            "access", "lit", "sidewalk"]:
    if col in paths.columns:
        print(
            f"{col}: "
            f"{paths[col].notna().sum()}/{len(paths)} available"
        )

print("\n===== INSPECTION COMPLETED =====")
