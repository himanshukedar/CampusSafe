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

# Select nodes inside campus
campus_nodes = [
    node for node, data in G.nodes(data=True)
    if boundary.covers(Point(data["x"], data["y"]))
]

# Create campus-only induced subgraph
CG = G.subgraph(campus_nodes).copy()

components = list(nx.weakly_connected_components(CG))
components.sort(key=len, reverse=True)

print("\n===== CAMPUS ONLY CONNECTIVITY =====")
print("Campus nodes:", CG.number_of_nodes())
print("Campus edges:", CG.number_of_edges())
print("Connected components:", len(components))

print("\nComponent sizes:")

for i, component in enumerate(components, start=1):
    subgraph = CG.subgraph(component)

    print(
        f"Component {i}: "
        f"Nodes={len(component)}, "
        f"Edges={subgraph.number_of_edges()}"
    )

print("\nIsolated campus nodes:",
      list(nx.isolates(CG)))
