
import pandas as pd
from pathlib import Path

OUTPUT = Path(__file__).resolve().parent / "output"

df = pd.read_csv(OUTPUT / "road_risk_scores.csv")

classified = df[
    df["risk_category"] != "Insufficient Data"
]

columns = [
    "segment_id",
    "osm_id",
    "highway_type",
    "surface",
    "lit",
    "sidewalk",
    "foot",
    "access",
    "maxspeed",
    "is_pedestrian_way",
    "latitude",
    "longitude",
    "risk_score",
    "risk_category",
    "risk_reasons"
]

print("\n===== SOURCE DATA VALIDATION =====")

print(
    classified[columns].to_string(
        index=False
    )
)

print("\n===== HIGH RISK SOURCE TAGS =====")

high = classified[
    classified["risk_category"] == "High"
]

print(
    high[columns].to_string(
        index=False
    )
)

print("\n===== VALIDATION COMPLETED =====")

