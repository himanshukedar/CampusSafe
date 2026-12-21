import osmnx as ox
import geopandas as gpd
import networkx as nx

from shapely.geometry import Point
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
OUTPUT = BASE_DIR / "output"

G = ox.load_graphml(
    filepath=OUTPUT / "vnit_walk_graph.graphml"
)

nodes, edges = ox.graph_to_gdfs(G)

nodes = nodes.to_crs("EPSG:32644")
edges = edges.to_crs("EPSG:32644")

component_nodes = [7984466632, 7984466634]

component_geometry = nodes.loc[
    component_nodes
].geometry.union_all()

print("\n===== COMPONENT 10 GAP INSPECTION =====")

print("\nComponent nodes:")

for node in component_nodes:
    print(node, nodes.loc[node].geometry)

print("\nNearest external edges:")

external_edges = edges.loc[
    [
        u not in component_nodes and v not in component_nodes
        for u, v, key in edges.index
    ]
].copy()

external_edges["distance_m"] = (
    external_edges.geometry.distance(component_geometry)
)

nearest = external_edges.nsmallest(5, "distance_m")

for (u, v, key), row in nearest.iterrows():

    print("\nFrom:", u, "To:", v)
    print("OSM ID:", row.get("osmid"))
    print("Highway:", row.get("highway"))
    print("Distance:", round(row["distance_m"], 2), "m")
    print("Geometry:", row.geometry)