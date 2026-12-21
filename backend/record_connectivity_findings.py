import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
OUTPUT = BASE_DIR / "output"

data = [{
    "component_id": 10,
    "footway_osm_id": 856317004,
    "nearby_road_osm_id": 264883963,
    "nearby_road_name": None,
    "road_type": "secondary",
    "footway_surface": "compacted",
    "road_surface": "concrete",
    "nearest_distance_m": 5.39,
    "sidewalk_tag": "Untagged",
    "crossing_tag": "Untagged",
    "access_status": "Unverified",
    "finding": "Potential pedestrian connectivity gap",
    "verification_status": "Requires Field Verification"
}]

df = pd.DataFrame(data)

file_path = OUTPUT / "connectivity_findings.csv"

df.to_csv(file_path, index=False)

print("===== CONNECTIVITY FINDING SAVED =====")
print(df.to_string(index=False))
print("\nSaved:", file_path)