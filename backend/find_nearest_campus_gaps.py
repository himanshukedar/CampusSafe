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

boundary = gpd.read_file(
    OUTPUT / "vnit_boundary.geojson"
).to_crs("EPSG:4326").geometry.union_all()

campus_nodes = {
    n for n, d in G.nodes(data=True)
    if boundary.covers(Point(d["x"], d["y"]))
}

CG = G.subgraph(campus_nodes).copy()

components = list(nx.weakly_connected_components(CG))
components.sort(key=len, reverse=True)

# Convert graph nodes and edges to projected GeoDataFrames
nodes, edges = ox.graph_to_gdfs(G)

nodes = nodes.to_crs("EPSG:32644")
edges = edges.to_crs("EPSG:32644")

# Ignore edges completely belonging to the current component
print("\n===== NEAREST CAMPUS NETWORK GAPS =====")

for i, component in enumerate(components, start=1):

    if i >= 11:
        continue

    component_points = nodes.loc[
        nodes.index.isin(component)
    ]

    external_nodes = nodes.loc[
        ~nodes.index.isin(component)
    ]

    external_edges = edges.loc[
        [
            (u not in component and v not in component)
            for u, v, key in edges.index
        ]
    ]

    nearest_node_dist = external_nodes.geometry.distance(
        component_points.geometry.unary_union
    )

    nearest_edge_dist = external_edges.geometry.distance(
        component_points.geometry.unary_union
    )

    nearest_node = nearest_node_dist.idxmin()
    nearest_edge = nearest_edge_dist.idxmin()

    print(f"\n--- COMPONENT {i} ---")
    print("Nodes:", len(component))

    print(
        "Nearest external node:",
        nearest_node,
        "| Distance:",
        round(nearest_node_dist.min(), 2), "m"
    )

    print(
        "Nearest external edge:",
        nearest_edge,
        "| Distance:",
        round(nearest_edge_dist.min(), 2), "m"
    )