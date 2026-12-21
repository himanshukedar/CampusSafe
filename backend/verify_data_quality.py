
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
FILE = BASE_DIR / "output" / "cleaned_road_infrastructure.csv"

df = pd.read_csv(FILE)

print("===== CATEGORY-AWARE DATA QUALITY AUDIT =====")

print("\n1. Category-wise average completeness:")

print(
    df.groupby("road_category")[
        "category_completeness_pct"
    ].mean().round(2)
)

print("\n2. Overall quality distribution:")

print(df["data_quality"].value_counts())

print("\n3. Quality by road category:")

print(
    pd.crosstab(
        df["road_category"],
        df["data_quality"]
    )
)

print("\n4. Completeness summary:")

print(
    df["category_completeness_pct"].describe().round(2)
)

print("\n===== VERIFICATION COMPLETED =====")
