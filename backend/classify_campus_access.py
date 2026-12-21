
import geopandas as gpd
import pandas as pd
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


def classify_access(row):
    access = str(row.get("access", "")).strip().lower()
    foot = str(row.get("foot", "")).strip().lower()

    # Detect contradictory tags first
    if access in ["private", "no"] and foot == "yes":
        return "Conflicting Tags"

    if access in ["private", "no"]:
        return "Restricted"

    if foot == "yes":
        return "Pedestrian Indicated"

    if access in ["", "nan", "none"]:
        return "Unverified"

    return "General Access Indicated"


paths["access_class"] = paths.apply(
    classify_access,
    axis=1
)

paths["verification_status"] = "Not Field Verified"

paths["risk_note"] = paths["access_class"].map({
    "Restricted": "Do not recommend without permission verification",
    "Pedestrian Indicated": "Pedestrian access indicated by OSM",
    "Unverified": "Access information needs verification",
    "General Access Indicated": "No explicit restriction found; verify access"
})

output_file = OUTPUT / "campus_access_classification.csv"

paths.drop(columns="geometry").to_csv(
    output_file,
    index=False
)

print("===== CAMPUS ACCESS CLASSIFICATION =====")

print(paths["access_class"].value_counts())

print("\nTotal features:", len(paths))
print("\nSaved:", output_file)

print("\n===== COMPLETED =====")

