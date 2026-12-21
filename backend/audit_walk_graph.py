
import osmnx as ox
import networkx as nx
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
OUTPUT = BASE_DIR / "output"

GRAPH_FILE = OUTPUT / "vnit_walk_graph.graphml"

print("Loading existing walking graph...")

# Load saved graph; no Overpass download required
G = ox.load_graphml(filepath=GRAPH_FILE)

print("\n===== CONNECTIVITY AUDIT =====")

print("Total nodes:", G.number_of_nodes())
print("Total edges:", G.number_of_edges())

# Connected components
components = list(nx.weakly_connected_components(G))

print("Connected components:", len(components))

component_sizes = sorted(
    [len(c) for c in components],
    reverse=True
)

print("\nTop 5 component sizes:")
for i, size in enumerate(component_sizes[:5], 1):
    print(f"Component {i}: {size} nodes")

if G.number_of_nodes() > 0:
    largest_component_pct = (
        component_sizes[0] / G.number_of_nodes()
    ) * 100
else:
    largest_component_pct = 0

print(
    "\nLargest component coverage:",
    round(largest_component_pct, 2), "%"
)

# Isolated nodes
isolated_nodes = list(nx.isolates(G))
print("Isolated nodes:", len(isolated_nodes))

print("\n===== STRUCTURAL VALIDATION =====")

# Self-loop check
self_loops = list(nx.selfloop_edges(G))
print("Self-loop edges:", len(self_loops))

# Node coordinate validation
invalid_nodes = [
    node for node, data in G.nodes(data=True)
    if not isinstance(data.get("x"), (int, float))
    or not isinstance(data.get("y"), (int, float))
]

print("Nodes with invalid coordinates:", len(invalid_nodes))

# Edge length validation
invalid_lengths = []

for u, v, key, data in G.edges(keys=True, data=True):
    length = data.get("length")

    if not isinstance(length, (int, float)) or length <= 0:
        invalid_lengths.append((u, v, key))

print("Edges with missing/invalid lengths:", len(invalid_lengths))

# Edge geometry validation
edges_without_geometry = sum(
    1 for _, _, _, data in G.edges(keys=True, data=True)
    if "geometry" not in data
)

print("Edges without explicit geometry:", edges_without_geometry)

print("\n===== AUDIT COMPLETED =====")
