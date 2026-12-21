import osmnx as ox
import networkx as nx
from shapely.geometry import Point
from pathlib import Path
import geopandas as gpd

BASE_DIR = Path(__file__).resolve().parent
OUTPUT = BASE_DIR / "output"

G = ox.load_graphml(
    filepath=OUTPUT / "vnit_walk_graph.graphml"
)

components = sorted(
    nx.weakly_connected_components(G),
    key=len,
    reverse=True
)

main_component = components[0]

main_points = [
    Point(G.nodes[n]["x"], G.nodes[n]["y"])
    for n in main_component
]

gdf = gpd.GeoDataFrame(
    geometry=main_points,
    crs="EPSG:4326"
).to_crs("EPSG:32644")

main_union = gdf.geometry.union_all()

print("\n===== DISCONNECTED COMPONENT GAP AUDIT =====")

for index, component in enumerate(components[1:], start=2):

    points = [
        Point(G.nodes[n]["x"], G.nodes[n]["y"])
        for n in component
    ]

    component_gdf = gpd.GeoDataFrame(
        geometry=points,
        crs="EPSG:4326"
    ).to_crs("EPSG:32644")

    distances = [
        point.distance(main_union)
        for point in component_gdf.geometry
    ]

    print(
        f"Component {index}: "
        f"Nodes={len(component)}, "
        f"Nearest distance={min(distances):.2f} m"
    )