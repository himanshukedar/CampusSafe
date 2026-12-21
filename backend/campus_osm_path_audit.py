
import geopandas as gpd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
OUTPUT = BASE_DIR / "output"

osm = gpd.read_file(
    OUTPUT / "complete_osm.geojson"
)

boundary = gpd.read_file(
    OUTPUT / "vnit_boundary.geojson"
).to_crs("EPSG:32644")

osm = osm.to_crs("EPSG:32644")
campus = boundary.geometry.union_all()

# Keep features that intersect VNIT campus
campus_osm = osm[
    osm.geometry.intersects(campus)
].copy()

print("===== VNIT RAW OSM PATH AUDIT =====")

print("\nTotal OSM features inside/intersecting campus:",
      len(campus_osm))

if "highway" in campus_osm.columns:

    paths = campus_osm[
        campus_osm["highway"].notna()
    ].copy()

    print("\nTotal highway features:",
          len(paths))

    print("\nHighway type distribution:")

    print(
        paths["highway"]
        .astype(str)
        .value_counts()
        .to_string()
    )

    print("\nGeometry distribution:")

    print(
        paths.geometry.geom_type.value_counts()
    )

else:
    print("\nHighway column not found!")

print("\n===== AUDIT COMPLETED =====")
