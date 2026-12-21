
import pandas as pd
from pathlib import Path

OUTPUT = Path(__file__).resolve().parent / "output"

FILE = OUTPUT / "cleaned_road_infrastructure.csv"

df = pd.read_csv(FILE)

indicators = [
    "highway_type",
    "road_category",
    "surface",
    "lit",
    "sidewalk",
    "foot",
    "access",
    "maxspeed",
    "is_pedestrian_way"
]

print("\n===== RISK INDICATOR DATA AUDIT =====")
print("Total road segments:", len(df))

for column in indicators:
    if column not in df.columns:
        print(f"\n{column}: COLUMN NOT FOUND")
        continue

    available = df[column].notna().sum()
    missing = df[column].isna().sum()

    print(f"\n--- {column.upper()} ---")
    print("Available:", available)
    print("Missing:", missing)
    print("Availability:", round(available / len(df) * 100, 2), "%")

    if available:
        print("Values:")
        print(df[column].value_counts().head(15).to_string())

print("\n===== CONNECTIVITY FINDINGS =====")

findings_file = OUTPUT / "connectivity_findings.csv"

if findings_file.exists():
    findings = pd.read_csv(findings_file)
    print("Total findings:", len(findings))

    if "finding" in findings.columns:
        print(findings["finding"].value_counts().to_string())

    if "verification_status" in findings.columns:
        print(findings["verification_status"].value_counts().to_string())
else:
    print("Connectivity findings file not found.")

print("\n===== CAMPUS ACCESS CLASSIFICATION =====")

access_file = OUTPUT / "campus_access_classification.csv"

if access_file.exists():
    access = pd.read_csv(access_file)
    print("Total campus records:", len(access))

    if "access_class" in access.columns:
        print(access["access_class"].value_counts().to_string())
else:
    print("Campus access file not found.")

print("\n===== AUDIT COMPLETED =====")

