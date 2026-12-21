import osmnx as ox
import networkx as nx
import geopandas as gpd
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
OUTPUT = BASE_DIR / "output"

G = ox.load_graphml(
    filepath=OUTPUT / "vnit_walk_graph.graphml"
)

boundary = gpd.read_file(
    OUTPUT / "vnit_boundary.geojson"
).to_crs("EPSG:4326").geometry.union_all()

components = list(nx.weakly_connected_components(G))
components.sort(key=len, reverse=True)

print("\n===== CAMPUS DISCONNECTED PATH INSPECTION =====")

for index, component in enumerate(components[1:], start=2):

    nodes = list(component)

    points = [
        (G.nodes[n]["y"], G.nodes[n]["x"])
        for n in nodes
    ]

    inside = sum(
        boundary.covers(
            gpd.points_from_xy([lon], [lat])[0]
        )
        for lat, lon in points
    )

    if inside == 0:
        continue

    edges = []

    for u, v, key, data in G.edges(
        component, keys=True, data=True
    ):
        if u in component and v in component:
            edges.append({
                "highway": data.get("highway", "unknown"),
                "length": round(data.get("length", 0), 2),
                "osm_id": data.get("osmid", "unknown")
            })

    print(f"\nComponent {index}")
    print("Nodes:", len(nodes))
    print("Nodes inside campus:", inside)
    print("Edges:", len(edges))
    print("Coordinates:", points)
    print("Edge details:", edges)