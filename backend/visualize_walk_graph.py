
import osmnx as ox
import geopandas as gpd
import matplotlib.pyplot as plt
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
OUTPUT = BASE_DIR / "output"

GRAPH_FILE = OUTPUT / "vnit_walk_graph.graphml"
BOUNDARY_FILE = OUTPUT / "vnit_boundary.geojson"

IMAGE_FILE = OUTPUT / "vnit_walk_network_boundary.jpg"

print("Loading walking graph...")
G = ox.load_graphml(GRAPH_FILE)

print("Loading VNIT boundary...")
boundary = gpd.read_file(BOUNDARY_FILE)

# Convert boundary to graph CRS
boundary = boundary.to_crs(G.graph["crs"])

print("Generating boundary overlay...")

fig, ax = ox.plot_graph(
    G,
    node_size=0,
    edge_color="blue",
    edge_linewidth=0.5,
    bgcolor="white",
    show=False,
    close=False
)

# Draw VNIT boundary
boundary.boundary.plot(
    ax=ax,
    color="red",
    linewidth=2,
    zorder=5
)

ax.set_title("VNIT Walking Network with Campus Boundary")

fig.savefig(
    IMAGE_FILE,
    dpi=180,
    bbox_inches="tight"
)

plt.close(fig)

print("\nMap saved:", IMAGE_FILE)
print("Boundary overlay completed!")
