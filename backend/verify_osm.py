import json
from collections import Counter

file_path = r"backend/output/campus.geojson"

with open(file_path, "r", encoding="utf-8") as f:
    data = json.load(f)

features = data.get("features", [])

print("\n===== OSM DATA VERIFICATION =====")

print("Total features:", len(features))

geometry_types = Counter()
highway_types = Counter()
missing_geometry = 0

for feature in features:
    geometry = feature.get("geometry")
    properties = feature.get("properties") or {}

    if geometry:
        geometry_types[geometry.get("type")] += 1
    else:
        missing_geometry += 1

    if properties.get("highway"):
        highway_types[str(properties["highway"])] += 1

print("\nGeometry types:")
for name, count in geometry_types.items():
    print(name, ":", count)

print("\nRoad types:")
for name, count in highway_types.items():
    print(name, ":", count)

print("\nMissing geometry:", missing_geometry)

print("\nSample road properties:")
for feature in features:
    props = feature.get("properties") or {}
    if props.get("highway"):
        print(props)
        break

print("\n===== VERIFICATION COMPLETE =====")

from collections import Counter

road_geometry = Counter()
road_features = []

for feature in features:
    props = feature.get("properties") or {}
    geom = feature.get("geometry") or {}

    if props.get("highway"):
        road_geometry[geom.get("type")] += 1

        if geom.get("type") in ["LineString", "MultiLineString"]:
            road_features.append(feature)

print("\n===== ROAD GEOMETRY ANALYSIS =====")

print("Highway features by geometry:")
for geometry, count in road_geometry.items():
    print(geometry, ":", count)

print("\nActual linear road/path features:", len(road_features))

print("\nSample linear road:")
if road_features:
    print(road_features[0]["properties"])
