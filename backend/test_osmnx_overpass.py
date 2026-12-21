
import osmnx as ox
from shapely.geometry import box

# Working Overpass server
ox.settings.overpass_url = "https://maps.mail.ru/osm/tools/overpass/api"
ox.settings.requests_timeout = 180

# Small test area (same area as previous API test)
polygon = box(79.05, 21.12, 79.06, 21.13)

tags = {
    "highway": True
}

try:
    print("Connecting to Overpass through OSMnx...")

    roads = ox.features_from_polygon(
        polygon,
        tags=tags
    )

    print("\nOSMnx connection successful!")
    print("Total features:", len(roads))
    print("\nHighway types:")
    print(roads["highway"].value_counts())

    roads.to_file(
        "backend/test_roads.geojson",
        driver="GeoJSON"
    )

    print("\nSaved: backend/test_roads.geojson")

except Exception as e:
    print("OSMnx fetch failed:")
    print(repr(e))
