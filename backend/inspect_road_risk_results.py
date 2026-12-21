
import pandas as pd
from pathlib import Path

OUTPUT = Path(__file__).resolve().parent / "output"

df = pd.read_csv(OUTPUT / "road_risk_scores.csv")

print("\n===== CLASSIFIED ROAD SEGMENTS =====")

classified = df[
    df["risk_category"] != "Insufficient Data"
].copy()

columns = [
    "segment_id",
    "osm_id",
    "highway_type",
    "risk_score",
    "evidence_coverage_pct",
    "risk_category",
    "data_confidence",
    "known_indicators",
    "risk_reasons"
]

print(classified[columns].to_string(index=False))

print("\n===== HIGH RISK SEGMENTS =====")

high = df[df["risk_category"] == "High"]

print(high[columns].to_string(index=False))

print("\n===== CONNECTIVITY FINDING MATCH =====")

matched = df[
    df["osm_id"].astype(str).isin(["856317004"])
]

print(matched[columns].to_string(index=False))

print("\n===== AUDIT SUMMARY =====")
print("Classified segments:", len(classified))
print("High risk:", len(high))
print("Medium risk:", (df["risk_category"] == "Medium").sum())
print("Low risk:", (df["risk_category"] == "Low").sum())

print("\n===== INSPECTION COMPLETED =====")
