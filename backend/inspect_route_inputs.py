
import osmnx as ox
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
OUTPUT = BASE_DIR / "output"

GRAPH_FILE = OUTPUT / "vnit_walk_graph.graphml"
RISK_FILE = OUTPUT / "road_risk_scores.csv"

print("Loading walking graph...")
G = ox.load_graphml(GRAPH_FILE)

print("\n===== WALKING GRAPH =====")
print("Nodes:", len(G.nodes))
print("Edges:", len(G.edges))
print("Graph CRS:", G.graph.get("crs"))

print("\n===== SAMPLE GRAPH EDGES =====")
for u, v, key, data in list(G.edges(keys=True, data=True))[:5]:
    print({
        "u": u,
        "v": v,
        "key": key,
        "osmid": data.get("osmid"),
        "highway": data.get("highway"),
        "length": data.get("length")
    })

print("\nLoading risk dataset...")
df = pd.read_csv(RISK_FILE)

print("\n===== RISK DATASET =====")
print("Records:", len(df))
print("Columns:", df.columns.tolist())

print("\n===== SAMPLE RISK RECORDS =====")
print(
    df[["segment_id", "osm_id", "highway_type",
        "risk_score", "risk_category", "access_status"]]
    .head(5)
    .to_string(index=False)
)

print("\n===== OSM ID FORMAT =====")
print("Risk OSM ID type:", df["osm_id"].dtype)
print("Missing OSM IDs:", df["osm_id"].isna().sum())

print("\n===== INSPECTION COMPLETED =====")
