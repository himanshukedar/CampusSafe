import osmnx as ox
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
OUTPUT = BASE_DIR / "output"

G = ox.load_graphml(
    filepath=OUTPUT / "vnit_walk_graph.graphml"
)

target_nodes = [
    6964530916,
    7258645397,
    308484347
]

for node in target_nodes:

    print("\n==============================")
    print("NODE:", node)
    print("Coordinates:", G.nodes[node]["y"], G.nodes[node]["x"])

    print("\nConnected edges:")

    for u, v, key, data in G.edges(
        node, keys=True, data=True
    ):
        print({
            "from": u,
            "to": v,
            "highway": data.get("highway"),
            "osmid": data.get("osmid"),
            "length": round(data.get("length", 0), 2)
        })

    print("\nDegree:", G.degree(node))