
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

print("===== CAMPUS ACCESS AUDIT =====")

print("\n1. ACCESS TAG DISTRIBUTION")
print(paths["access"].fillna("untagged").value_counts())

print("\n2. ACCESS BY HIGHWAY TYPE")
print(
    paths.groupby(
        ["highway", "access"],
        dropna=False
    ).size().to_string()
)

print("\n3. FOOT ACCESS DISTRIBUTION")
print(paths["foot"].fillna("untagged").value_counts())

print("\n4. FOOTWAY DETAILS")
footways = paths[paths["highway"] == "footway"]

cols = [
    c for c in [
        "highway", "access", "foot",
        "surface", "name"
    ] if c in footways.columns
]

print(footways[cols].to_string(index=False))

print("\n===== AUDIT COMPLETED =====")
