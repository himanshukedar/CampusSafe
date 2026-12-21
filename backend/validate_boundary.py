
import csv
import json
from pathlib import Path
from shapely.geometry import shape
from pyproj import Geod

BASE_DIR = Path(__file__).resolve().parent
CSV_FILE = BASE_DIR / "output" / "road_segments.csv"

# VNIT Nagpur approximate centre
VNIT_LAT = 21.1230
VNIT_LON = 79.0510
RADIUS_KM = 2.0

geod = Geod(ellps="WGS84")

inside = 0
outside = 0
invalid = 0

with open(CSV_FILE, encoding="utf-8") as f:
    reader = csv.DictReader(f)

    for row in reader:
        try:
            geom = shape(json.loads(row["geometry"]))

            if geom.is_empty or not geom.is_valid:
                invalid += 1
                continue

            # Representative point of road geometry
            point = geom.representative_point()

            _, _, distance = geod.inv(
                VNIT_LON, VNIT_LAT,
                point.x, point.y
            )

            distance_km = distance / 1000

            if distance_km <= RADIUS_KM:
                inside += 1
            else:
                outside += 1

        except Exception:
            invalid += 1

print("\n===== VNIT BOUNDARY VALIDATION =====")
print("Inside 1.5 km:", inside)
print("Outside 1.5 km:", outside)
print("Invalid:", invalid)
print("Total:", inside + outside + invalid)
