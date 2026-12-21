
import osmnx as ox
import geopandas as gpd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
OUTPUT = BASE_DIR / "output"

G = ox.load_graphml(OUTPUT / "vnit_walk_graph.graphml")

# Load campus boundary
boundary = gpd.read_file(
    OUTPUT / "vnit_boundary.geojson"
).to_crs("EPSG:32644")

campus = boundary.geometry.union_all()

# Convert graph to GeoDataFrames
nodes, edges = ox.graph_to_gdfs(G)

# Reproject to metric CRS
nodes = nodes.to_crs("EPSG:32644")
edges = edges.to_crs("EPSG:32644")

# Campus node classification
nodes["inside_campus"] = nodes.geometry.within(campus)

# Edge classification using actual geometry intersection
edges["inside_length_m"] = edges.geometry.intersection(campus).length
edges["total_length_m"] = edges.geometry.length

edges["outside_length_m"] = (
    edges["total_length_m"] - edges["inside_length_m"]
)

edges["crosses_boundary"] = (
    (edges["inside_length_m"] > 0) &
    (edges["outside_length_m"] > 0)
)

print("===== IMPROVED CAMPUS NETWORK AUDIT =====")

print("\nNODES")
print("Total:", len(nodes))
print("Inside:", nodes["inside_campus"].sum())
print("Outside:", (~nodes["inside_campus"]).sum())

print("\nEDGES")
print("Total:", len(edges))
print("Fully inside:", (
    edges["outside_length_m"] < 0.01
).sum())
print("Fully outside:", (
    edges["inside_length_m"] < 0.01
).sum())
print("Crossing boundary:", edges["crosses_boundary"].sum())

print("\nLENGTH")
print("Total network length (km):",
      round(edges["total_length_m"].sum() / 1000, 2))
print("Inside campus length (km):",
      round(edges["inside_length_m"].sum() / 1000, 2))
print("Outside campus length (km):",
      round(edges["outside_length_m"].sum() / 1000, 2))

print("\n===== AUDIT COMPLETED =====")
