
import osmnx as ox
import networkx as nx
import geopandas as gpd
import pandas as pd

from shapely.geometry import Point
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
OUTPUT = BASE_DIR / "output"

GRAPH_FILE = OUTPUT / "vnit_walk_graph.graphml"
BOUNDARY_FILE = OUTPUT / "vnit_boundary.geojson"

print("Loading walking graph...")

G = ox.load_graphml(GRAPH_FILE)

boundary = (
    gpd.read_file(BOUNDARY_FILE)
    .to_crs("EPSG:4326")
    .geometry.union_all()
)

# Include interior and boundary nodes
campus_nodes = {
    node
    for node, data in G.nodes(data=True)
    if boundary.covers(Point(data["x"], data["y"]))
}

CG = G.subgraph(campus_nodes).copy()

components = sorted(
    nx.weakly_connected_components(CG),
    key=len,
    reverse=True
)

# Largest component of the complete walking network
main_component = max(
    nx.weakly_connected_components(G),
    key=len
)

records = []

for component_id, component in enumerate(components, start=1):

    internal_edges = list(
        CG.subgraph(component).edges(keys=True, data=True)
    )

    external_connections = set()
    external_nodes = set()

    for node in component:

        for u, v, key, data in G.out_edges(
            node, keys=True, data=True
        ):
            if v not in campus_nodes:
                external_connections.add(
                    (u, v, str(data.get("osmid")))
                )
                external_nodes.add(v)

        for u, v, key, data in G.in_edges(
            node, keys=True, data=True
        ):
            if u not in campus_nodes:
                external_connections.add(
                    (u, v, str(data.get("osmid")))
                )
                external_nodes.add(u)

    main_connected = any(
        node in main_component
        for node in external_nodes
    )

    osm_ids = set()

    for u, v, key, data in internal_edges:
        osm = data.get("osmid", [])
        if not isinstance(osm, list):
            osm = [osm]

        osm_ids.update(map(str, osm))

    if main_connected:
        classification = "Connected to main network via outside nodes"
    elif external_connections:
        classification = "External connection found; main link unverified"
    else:
        classification = "No direct external graph connection"

    records.append({
        "component_id": component_id,
        "campus_nodes": len(component),
        "internal_edges": len(internal_edges),
        "node_ids": ", ".join(map(str, sorted(component))),
        "osm_ids": ", ".join(sorted(osm_ids)),
        "external_connection_count": len(external_connections),
        "external_node_ids": ", ".join(
            map(str, sorted(external_nodes))
        ),
        "connected_to_main_network": main_connected,
        "classification": classification,
        "field_verification": "Required"
    })

df = pd.DataFrame(records)

output_file = (
    OUTPUT / "final_campus_connectivity_classification.csv"
)

df.to_csv(output_file, index=False)

print("\n===== FINAL CAMPUS CONNECTIVITY =====")
print("Campus nodes:", len(campus_nodes))
print("Campus edges:", CG.number_of_edges())
print("Connected components:", len(components))

print("\nComponent classification:")
print(df.to_string(index=False))

print("\nReport saved:", output_file)
print("\n===== VALIDATION =====")
print("Unique component IDs:", df["component_id"].nunique())
print("Missing classifications:", df["classification"].isna().sum())
print("Total classified components:", len(df))
