
import osmnx as ox
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
OUTPUT = BASE_DIR / "output"

G = ox.load_graphml(OUTPUT / "vnit_walk_graph.graphml")
df = pd.read_csv(OUTPUT / "road_risk_scores.csv")

# Build a lookup of OSM IDs present in the risk dataset
risk_ids = set(df["osm_id"].dropna().astype(int))

matched_edges = 0
unmatched_edges = 0
matched_osm_ids = set()
unmatched_osm_ids = set()

def normalize_osmids(value):
    if isinstance(value, list):
        values = value
    else:
        values = [value]

    result = set()
    for item in values:
        try:
            result.add(int(item))
        except (ValueError, TypeError):
            continue

    return result

# Check every directed graph edge
for u, v, key, data in G.edges(keys=True, data=True):
    edge_ids = normalize_osmids(data.get("osmid"))

    common_ids = edge_ids.intersection(risk_ids)

    if common_ids:
        matched_edges += 1
        matched_osm_ids.update(common_ids)
    else:
        unmatched_edges += 1
        unmatched_osm_ids.update(edge_ids)

total_edges = matched_edges + unmatched_edges

print("\n===== GRAPH-RISK MATCHING REPORT =====")
print("Total graph edges:", total_edges)
print("Matched graph edges:", matched_edges)
print("Unmatched graph edges:", unmatched_edges)

if total_edges:
    print(
        "Edge matching percentage:",
        round(matched_edges / total_edges * 100, 2), "%"
    )

print("\nUnique matched OSM IDs:", len(matched_osm_ids))
print("Unique unmatched OSM IDs:", len(unmatched_osm_ids))

print("\nRisk dataset unique OSM IDs:", len(risk_ids))
print(
    "Risk OSM IDs found in graph:",
    len(risk_ids.intersection(matched_osm_ids))
)

print("\nSample unmatched OSM IDs:")
print(sorted(unmatched_osm_ids)[:20])

print("\n===== MATCHING AUDIT COMPLETED =====")
