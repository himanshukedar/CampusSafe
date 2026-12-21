
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
FILE = BASE_DIR / "output" / "road_risk_scores.csv"

print("Loading risk intelligence dataset...")
df = pd.read_csv(FILE)

print("\n===== RISK INTELLIGENCE VALIDATION =====")

# 1. Record and ID validation
print("\n1. RECORD VALIDATION")
print("Total records:", len(df))
print("Duplicate segment IDs:", df["segment_id"].duplicated().sum())
print("Missing segment IDs:", df["segment_id"].isna().sum())

# 2. Required columns
required = [
    "segment_id", "osm_id", "risk_score", "risk_category",
    "evidence_coverage_pct", "data_confidence",
    "access_status", "risk_alerts",
    "field_verification_required"
]

print("\n2. REQUIRED COLUMN VALIDATION")
for col in required:
    print(f"{col}: {col in df.columns}")

# 3. Risk score validation
print("\n3. RISK SCORE VALIDATION")
print("Missing scores:", df["risk_score"].isna().sum())
print("Scores below 0:", (df["risk_score"] < 0).sum())
print("Scores above 100:", (df["risk_score"] > 100).sum())

# 4. Evidence coverage validation
print("\n4. EVIDENCE COVERAGE VALIDATION")
coverage = df["evidence_coverage_pct"]
print("Missing coverage:", coverage.isna().sum())
print("Below 0:", (coverage < 0).sum())
print("Above 100:", (coverage > 100).sum())

# 5. Risk category consistency
print("\n5. RISK CATEGORY CONSISTENCY")

expected = []
for _, row in df.iterrows():
    score = row["risk_score"]
    evidence = row["evidence_coverage_pct"]

    if evidence < 50:
        expected.append("Insufficient Data")
    elif score <= 30:
        expected.append("Low")
    elif score <= 60:
        expected.append("Medium")
    else:
        expected.append("High")

mismatch = (df["risk_category"] != expected).sum()
print("Category mismatches:", mismatch)

# 6. Field verification consistency
print("\n6. FIELD VERIFICATION")
print("Missing flags:",
      df["field_verification_required"].isna().sum())

print("\nFlag distribution:")
print(df["field_verification_required"].value_counts())

# 7. Risk alert validation
print("\n7. RISK ALERTS")
alerts = df["risk_alerts"].fillna("").astype(str).str.strip()

has_alert = (
    alerts.ne("") &
    alerts.ne("No alert triggered by current rules")
)

print("Segments with alerts:", has_alert.sum())
print("Segments without alerts:", (~has_alert).sum())

flagged = (
    df["field_verification_required"].astype(str).str.strip() == "Yes"
)
print("Alert/verification mismatches:", (has_alert != flagged).sum())

# 8. Access status validation
print("\n8. ACCESS STATUS")
print(df["access_status"].value_counts(dropna=False))

# 9. Final summary
print("\n===== VALIDATION SUMMARY =====")
checks = {
    "No duplicate segment IDs": df["segment_id"].duplicated().sum() == 0,
    "No missing risk scores": df["risk_score"].isna().sum() == 0,
    "Risk scores within 0-100": (
        df["risk_score"].between(0, 100).all()
    ),
    "Evidence coverage within 0-100": coverage.between(0, 100).all(),
    "Risk categories consistent": mismatch == 0,
    "Alert flags consistent": (has_alert == flagged).all()
}

for name, passed in checks.items():
    print(f"{'PASS' if passed else 'CHECK'}: {name}")

print("\nVALIDATION COMPLETED")
