import pandas as pd
from pathlib import Path

FILE = Path("backend/output/road_risk_scores.csv")
df = pd.read_csv(FILE)

print("===== RISK ALERT DIAGNOSTIC =====")

print("\n1. Most common alert values:")
print(df["risk_alerts"].value_counts(dropna=False).head(20))

print("\n2. Sample records marked not flagged:")
print(
    df.loc[
        df["field_verification_required"] == "Not flagged by current rules",
        ["segment_id", "risk_alerts", "field_verification_required"]
    ].head(10).to_string(index=False)
)

print("\n3. Sample records marked for verification:")
print(
    df.loc[
        df["field_verification_required"] == "Yes",
        ["segment_id", "risk_alerts", "field_verification_required"]
    ].head(10).to_string(index=False)
)