
import osmnx as ox
import geopandas as gpd
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
OUTPUT = BASE_DIR / "output"

G = ox.load_graphml(
    OUTPUT / "vnit_walk_graph.graphml"
)

boundary = gpd.read_file(
    OUTPUT / "vnit_boundary.geojson"
).to_crs("EPSG:32644")

campus = boundary.geometry.union_all()

nodes, edges = ox.graph_to_gdfs(G)

edges = edges.to_crs("EPSG:32644")

# Calculate the part of each edge inside campus
edges["inside_length_m"] = (
    edges.geometry.intersection(campus).length
)

campus_edges = edges[
    edges["inside_length_m"] > 0
].copy()

# Convert highway values into readable categories
campus_edges["highway"] = (
    campus_edges["highway"].astype(str)
)

print("===== VNIT CAMPUS PATH TYPE AUDIT =====")

print("\nTotal campus edge records:",
      len(campus_edges))

print("\nHighway type distribution:")
print(
    campus_edges["highway"].value_counts()
)

print("\nPath length by highway type (metres):")
print(
    campus_edges.groupby("highway")[
        "inside_length_m"
    ].sum().round(2).sort_values(ascending=False)
)

print("\n===== AUDIT COMPLETED =====")
