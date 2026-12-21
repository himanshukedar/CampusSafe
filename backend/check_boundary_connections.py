import osmnx as ox
import geopandas as gpd
from shapely.geometry import Point
from pathlib import Path
from collections import defaultdict

BASE_DIR = Path(__file__).resolve().parent
OUTPUT = BASE_DIR / "output"

G = ox.load_graphml(
    filepath=OUTPUT / "vnit_walk_graph.graphml"
)

boundary = gpd.read_file(
    OUTPUT / "vnit_boundary.geojson"
).to_crs("EPSG:4326").geometry.union_all()

campus_nodes = {
    node for node, data in G.nodes(data=True)
    if boundary.covers(Point(data["x"], data["y"]))
}

CG = G.subgraph(campus_nodes).copy()

components = list(__import__("networkx").weakly_connected_components(CG))
components.sort(key=len, reverse=True)

print("\n===== CAMPUS BOUNDARY CONNECTION AUDIT =====")

for i, component in enumerate(components, start=1):

    connections = []

    for node in component:

        # Campus node -> outside node
        for u, v, key, data in G.out_edges(
            node, keys=True, data=True
        ):
            if v not in campus_nodes:
                connections.append((u, v, data))

        # Outside node -> campus node
        for u, v, key, data in G.in_edges(
            node, keys=True, data=True
        ):
            if u not in campus_nodes:
                connections.append((u, v, data))

    # Remove duplicate directed edge records
    unique = {
        (u, v, str(data.get("osmid")))
        for u, v, data in connections
    }

    print(f"\n--- COMPONENT {i} ---")
    print("Campus nodes:", len(component))
    print("Boundary connections:", len(unique))

    for u, v, osm_id in sorted(unique, key=str):
        print(
            f"Edge: {u} -> {v} | "
            f"OSM ID: {osm_id}"
        )
        