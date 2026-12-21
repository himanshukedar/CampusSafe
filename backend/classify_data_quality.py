
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
INPUT_FILE = BASE_DIR / "output" / "cleaned_road_infrastructure.csv"
OUTPUT_FILE = BASE_DIR / "output" / "road_data_quality.csv"

df = pd.read_csv(INPUT_FILE)

# Classify based on availability of 10 selected OSM attributes.
def classify_quality(completeness):
    if completeness >= 30:
        return "High"
    elif completeness >= 10:
        return "Medium"
    else:
        return "Low"

df["data_quality"] = df["attribute_completeness_pct"].apply(
    classify_quality
)

df.to_csv(OUTPUT_FILE, index=False)

print("===== DATA QUALITY CLASSIFICATION =====")
print("\nQuality distribution:")
print(df["data_quality"].value_counts())

print("\nQuality by road category:")
print(
    df.groupby(["road_category", "data_quality"])
    .size()
    .unstack(fill_value=0)
)

print("\nOutput saved:", OUTPUT_FILE)
print("Total segments:", len(df))
print("\nClassification completed successfully!")
