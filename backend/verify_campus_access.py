
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
OUTPUT = BASE_DIR / "output"

df = pd.read_csv(
    OUTPUT / "campus_access_classification.csv"
)

print("===== ACCESS DATA VALIDATION =====")

print("\nTotal records:", len(df))

print("\nDuplicate records:", df.duplicated().sum())

print("\nMissing access_class:",
      df["access_class"].isna().sum())

print("\nClassification counts:")
print(df["access_class"].value_counts())

print("\nMissing verification status:",
      df["verification_status"].isna().sum())

print("\nMissing geometry:",
      df["geometry"].isna().sum()
      if "geometry" in df.columns
      else "Geometry not exported")

print("\nRequired columns:")
for col in [
    "highway", "access", "foot",
    "access_class", "verification_status"
]:
    print(col, ":", col in df.columns)

print("\n===== VALIDATION COMPLETED =====")
