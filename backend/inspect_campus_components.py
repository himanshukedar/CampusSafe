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

campus_nodes = [
    node for node, data in G.nodes(data=True)
    if boundary.covers(Point(data["x"], data["y"]))
]

CG = G.subgraph(campus_nodes).copy()

components = list(nx.weakly_connected_components(CG))
components.sort(key=len, reverse=True)

print("\n===== CAMPUS COMPONENT DETAILS =====")

for i, component in enumerate(components, start=1):

    print(f"\n--- COMPONENT {i} ---")

    for node in sorted(component, key=str):
        data = G.nodes[node]

        print(
            f"NODE: {node} | "
            f"Lat: {data['y']} | "
            f"Lon: {data['x']} | "
            f"Degree: {CG.degree(node)}"
        )

    for u, v, key, data in CG.subgraph(component).edges(
        keys=True, data=True
    ):
        print(
            f"EDGE: {u} -> {v} | "
            f"OSM ID: {data.get('osmid')} | "
            f"Highway: {data.get('highway')} | "
            f"Length: {data.get('length', 0):.2f}m"
        )