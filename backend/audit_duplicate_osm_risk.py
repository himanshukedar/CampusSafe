
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
FILE = BASE_DIR / "output" / "road_risk_scores.csv"

df = pd.read_csv(FILE)

print("===== DUPLICATE OSM RISK AUDIT =====")

counts = df.groupby("osm_id").size()
duplicates = counts[counts > 1]

print("Total records:", len(df))
print("Unique OSM IDs:", df["osm_id"].nunique())
print("OSM IDs with multiple records:", len(duplicates))
print("Additional segment records:", duplicates.sum() - len(duplicates))

if len(duplicates) > 0:
    duplicate_df = df[df["osm_id"].isin(duplicates.index)]

    summary = duplicate_df.groupby("osm_id").agg(
        segment_count=("segment_id", "count"),
        risk_min=("risk_score", "min"),
        risk_max=("risk_score", "max"),
        risk_mean=("risk_score", "mean"),
        categories=("risk_category", lambda x: " | ".join(sorted(set(x)))),
        access_statuses=("access_status", lambda x: " | ".join(sorted(set(x))))
    ).reset_index()

    summary["risk_variation"] = (
        summary["risk_max"] - summary["risk_min"]
    )

    print("\nDuplicate OSM ID details:")
    print(summary.to_string(index=False))

    print("\nRecords with duplicate OSM IDs:")
    print(
        duplicate_df[
            ["segment_id", "osm_id", "risk_score",
             "risk_category", "access_status"]
        ].sort_values("osm_id").to_string(index=False)
    )

print("\n===== AUDIT COMPLETED =====")
