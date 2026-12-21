import osmnx as ox
import networkx as nx
import geopandas as gpd

from shapely.geometry import Point
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
OUTPUT = BASE_DIR / "output"

G = ox.load_graphml(
    filepath=OUTPUT / "vnit_walk_graph.graphml"
)

boundary = gpd.read_file(
    OUTPUT / "vnit_boundary.geojson"
).to_crs("EPSG:4326").geometry.union_all()

print("\n===== ISOLATED NODE AUDIT =====")

for node in G.nodes:

    if G.degree(node) == 0:

        lat = G.nodes[node]["y"]
        lon = G.nodes[node]["x"]

        point = Point(lon, lat)

        print("\nNode ID:", node)
        print("Latitude:", lat)
        print("Longitude:", lon)
        print("Inside campus:", boundary.covers(point))
        print("Node attributes:", dict(G.nodes[node]))