
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
FILE = BASE_DIR / "output" / "cleaned_road_infrastructure.csv"

df = pd.read_csv(FILE)

print("===== ROAD DATA AUDIT =====")

columns = [
    "highway_type",
    "surface",
    "lit",
    "sidewalk",
    "foot",
    "bicycle",
    "lanes",
    "width",
    "maxspeed",
    "access",
    "smoothness"
]

for col in columns:
    if col not in df.columns:
        continue

    print(f"\n--- {col.upper()} ---")
    print("Available:", df[col].notna().sum())
    print("Missing:", df[col].isna().sum())

    print("\nActual values:")
    print(df[col].value_counts(dropna=False).head(15))

print("\n===== ROAD CATEGORY SUMMARY =====")
print(
    df.groupby("road_category").agg(
        total_segments=("segment_id", "count"),
        avg_length=("segment_length_m", "mean"),
        avg_completeness=("attribute_completeness_pct", "mean")
    ).round(2)
)

print("\n===== AUDIT COMPLETED =====")
