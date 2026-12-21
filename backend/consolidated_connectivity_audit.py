import osmnx as ox
import networkx as nx
import geopandas as gpd
import pandas as pd

from shapely.geometry import Point
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
OUTPUT = BASE_DIR / "output"

GRAPH_FILE = OUTPUT / "vnit_walk_graph.graphml"

print("Loading walking graph...")

G = ox.load_graphml(filepath=GRAPH_FILE)

boundary = gpd.read_file(
    OUTPUT / "vnit_boundary.geojson"
).to_crs("EPSG:4326").geometry.union_all()

components = sorted(
    nx.weakly_connected_components(G),
    key=len,
    reverse=True
)

main_component = components[0]

# Project main-network nodes
main_gdf = gpd.GeoDataFrame(
    {"node": list(main_component)},
    geometry=[
        Point(G.nodes[n]["x"], G.nodes[n]["y"])
        for n in main_component
    ],
    crs="EPSG:4326"
).to_crs("EPSG:32644")

main_union = main_gdf.geometry.union_all()

records = []

for index, component in enumerate(components[1:], start=2):

    nodes = list(component)

    points = [
        Point(G.nodes[n]["x"], G.nodes[n]["y"])
        for n in nodes
    ]

    component_gdf = gpd.GeoDataFrame(
        geometry=points,
        crs="EPSG:4326"
    )

    inside = sum(
        boundary.covers(point)
        for point in points
    )

    projected = component_gdf.to_crs("EPSG:32644")

    distances = [
        point.distance(main_union)
        for point in projected.geometry
    ]

    edges = list(
        G.subgraph(component).edges(keys=True, data=True)
    )

    highways = set()
    osm_ids = set()
    access_tags = set()

    for u, v, key, data in edges:

        highway = data.get("highway", "Unknown")
        highways.update(
            highway if isinstance(highway, list) else [highway]
        )

        osm = data.get("osmid", [])
        osm_ids.update(
            osm if isinstance(osm, list) else [osm]
        )

        access = data.get("access")
        if access is not None:
            access_tags.add(str(access))

    records.append({
        "component_id": index,
        "nodes": len(nodes),
        "edges": len(edges),
        "nodes_inside_campus": inside,
        "highway_types": ", ".join(sorted(highways)),
        "osm_ids": ", ".join(map(str, sorted(osm_ids))),
        "access_tags": ", ".join(sorted(access_tags)) or "Untagged",
        "nearest_main_network_m": round(min(distances), 2),
        "investigation_status": "Pending"
    })

df = pd.DataFrame(records)

csv_path = OUTPUT / "consolidated_connectivity_audit.csv"

df.to_csv(csv_path, index=False)

print("\n===== CONSOLIDATED CONNECTIVITY AUDIT =====")
print(df.to_string(index=False))

print("\nTotal disconnected components:", len(df))
print("Report saved:", csv_path)
