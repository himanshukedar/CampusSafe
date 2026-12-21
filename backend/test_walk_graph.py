
import osmnx as ox
import geopandas as gpd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
STUDY_FILE = BASE_DIR / "output" / "study_area.geojson"

ox.settings.use_cache = True
ox.settings.overpass_url = (
    "https://maps.mail.ru/osm/tools/overpass/api"
)
ox.settings.requests_timeout = 180

print("Reading existing VNIT study area...")

gdf = gpd.read_file(STUDY_FILE)

print("\n===== STUDY AREA CHECK =====")
print("CRS:", gdf.crs)
print("Features:", len(gdf))
print("Geometry types:", gdf.geometry.geom_type.value_counts())

# Convert to latitude-longitude
gdf = gdf.to_crs("EPSG:4326")

# Combine study area geometries
polygon = gdf.geometry.unary_union

print("Polygon type:", polygon.geom_type)
print("Bounds:", polygon.bounds)
print("Area geometry valid:", polygon.is_valid)

if polygon.geom_type not in ["Polygon", "MultiPolygon"]:
    raise ValueError("Study area is not a valid polygon.")

print("\nDownloading walking graph...")

G = ox.graph_from_polygon(
    polygon,
    network_type="walk",
    simplify=True,
    retain_all=True
)

print("\n===== WALK GRAPH SUMMARY =====")
print("Nodes:", len(G.nodes))
print("Edges:", len(G.edges))
print("CRS:", G.graph["crs"])

if len(G.nodes) == 0 or len(G.edges) == 0:
    raise ValueError("Walking graph is empty. Check OSM coverage.")

print("\nGraph successfully generated!")
