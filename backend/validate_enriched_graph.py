
import osmnx as ox
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
FILE = BASE_DIR / "output" / "risk_enriched_walk_graph.graphml"

print("Loading enriched graph...")
G = ox.load_graphml(FILE)

# Extract graph edge attributes
edges = pd.DataFrame([
    {
        "u": u,
        "v": v,
        "risk_score": data.get("risk_score"),
        "risk_category": data.get("risk_category"),
        "access_status": data.get("access_status"),
        "route_eligibility": data.get("route_eligibility"),
        "evidence_coverage_pct": data.get("evidence_coverage_pct"),
        "risk_alerts": data.get("risk_alerts")
    }
    for u, v, key, data in G.edges(keys=True, data=True)
])

# GraphML may load numeric attributes as strings.
edges["risk_score"] = pd.to_numeric(
    edges["risk_score"], errors="coerce"
)

edges["evidence_coverage_pct"] = pd.to_numeric(
    edges["evidence_coverage_pct"], errors="coerce"
)

print("\n===== ENRICHED GRAPH VALIDATION =====")

print("Nodes:", G.number_of_nodes())
print("Edges:", G.number_of_edges())

# Missing values
print("\n1. MISSING VALUE CHECK")
for col in edges.columns:
    print(f"{col}: {edges[col].isna().sum()}")

# Risk categories
print("\n2. RISK CATEGORY DISTRIBUTION")
print(edges["risk_category"].value_counts(dropna=False))

# Access status
print("\n3. ACCESS STATUS DISTRIBUTION")
print(edges["access_status"].value_counts(dropna=False))

# Route eligibility
print("\n4. ROUTE ELIGIBILITY DISTRIBUTION")
print(edges["route_eligibility"].value_counts(dropna=False))

# Risk score range
print("\n5. RISK SCORE RANGE")
print("Minimum:", edges["risk_score"].min())
print("Maximum:", edges["risk_score"].max())

print("\n6. RESTRICTED EDGES")
print(
    edges[edges["route_eligibility"] == "Restricted"]
    .head(10).to_string(index=False)
)

print("\n7. EDGES REQUIRING VERIFICATION")
print(
    edges[edges["route_eligibility"] == "Needs Verification"]
    .head(10).to_string(index=False)
)

# Validation checks
print("\n===== VALIDATION SUMMARY =====")

checks = {
    "Correct edge count": len(edges) == 10580,
    "No missing risk scores": edges["risk_score"].notna().all(),
    "No unmatched edges": (edges["risk_score"] >= 0).all(),
    "Valid risk score range": edges["risk_score"].between(0, 100).all(),
    "No missing access status": edges["access_status"].notna().all(),
    "No missing route eligibility": edges["route_eligibility"].notna().all(),
    "Valid evidence coverage": (
        edges["evidence_coverage_pct"].between(0, 100).all()
    )
}

for name, passed in checks.items():
    print(f"{'PASS' if passed else 'CHECK'}: {name}")

print("\nVALIDATION COMPLETED")
