
import ast
import osmnx as ox
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
OUTPUT = BASE_DIR / "output"

GRAPH_FILE = OUTPUT / "vnit_walk_graph.graphml"
RISK_FILE = OUTPUT / "road_risk_scores.csv"
OUTPUT_FILE = OUTPUT / "risk_enriched_walk_graph.graphml"

print("Loading walking graph and risk dataset...")

G = ox.load_graphml(GRAPH_FILE)
df = pd.read_csv(RISK_FILE)

# Create one risk record per OSM ID.
# Duplicate OSM IDs have already been audited.
risk_lookup = (
    df.sort_values("segment_id")
    .drop_duplicates(subset="osm_id")
    .set_index("osm_id")
    .to_dict("index")
)


def normalize_osmids(value):
    if isinstance(value, str):
        try:
            parsed = ast.literal_eval(value)
            values = parsed if isinstance(parsed, list) else [parsed]
        except (ValueError, SyntaxError):
            values = [value]
    elif isinstance(value, list):
        values = value
    else:
        values = [value]

    result = set()

    for item in values:
        try:
            result.add(int(item))
        except (ValueError, TypeError):
            continue

    return result


def classify_edge_access(records):
    statuses = {
        str(record["access_status"]).strip()
        for record in records
    }

    # Conflicting tags must be separately identified.
    if "Conflicting Tags" in statuses:
        return "Needs Verification"

    # Explicit access restriction.
    if "Restricted (OSM tag)" in statuses:
        return "Restricted"

    if "Unverified" in statuses:
        return "Unverified"

    if "Permissive access indicated" in statuses:
        return "Permissive access indicated"

    if "Pedestrian access indicated" in statuses:
        return "Pedestrian access indicated"

    return "Unknown"


print("Attaching risk information to graph edges...")

matched = 0
unmatched = 0
restricted = 0
verification_required = 0
provisional = 0

for u, v, key, data in G.edges(keys=True, data=True):

    edge_ids = normalize_osmids(data.get("osmid"))

    records = [
        risk_lookup[osm_id]
        for osm_id in edge_ids
        if osm_id in risk_lookup
    ]

    if not records:
        unmatched += 1

        data["risk_score"] = -1.0
        data["risk_category"] = "Unknown"
        data["access_status"] = "Unknown"
        data["route_eligibility"] = "Needs Verification"
        data["evidence_coverage_pct"] = 0.0
        data["risk_alerts"] = "No matching risk record"

        verification_required += 1
        continue

    matched += 1

    # Use highest risk score conservatively.
    highest_risk = max(
        records,
        key=lambda record: float(record["risk_score"])
    )

    access_status = classify_edge_access(records)

    data["risk_score"] = float(highest_risk["risk_score"])
    data["risk_category"] = str(highest_risk["risk_category"])
    data["access_status"] = access_status

    data["evidence_coverage_pct"] = min(
        float(record["evidence_coverage_pct"])
        for record in records
    )

    # Separate route eligibility classifications.
    if access_status == "Restricted":
        data["route_eligibility"] = "Restricted"
        restricted += 1

    elif access_status == "Needs Verification":
        data["route_eligibility"] = "Needs Verification"
        verification_required += 1

    else:
        data["route_eligibility"] = "Provisional"
        provisional += 1

    # Combine alerts without duplicating them.
    alerts = sorted({
        str(record["risk_alerts"])
        for record in records
        if str(record["risk_alerts"]).strip()
        not in ["", "No alert triggered by current rules"]
    })

    data["risk_alerts"] = (
        " | ".join(alerts) if alerts else "None"
    )

    data["matched_osm_ids"] = ",".join(
        str(osm_id)
        for osm_id in sorted(edge_ids.intersection(risk_lookup.keys()))
    )

print("Saving enriched graph...")

ox.save_graphml(G, filepath=OUTPUT_FILE)

print("\n===== RISK-ENRICHED GRAPH REPORT =====")

print("Total graph edges:", G.number_of_edges())
print("Matched edges:", matched)
print("Unmatched edges:", unmatched)

print("\nRoute eligibility:")
print("Provisional:", provisional)
print("Restricted:", restricted)
print("Needs Verification:", verification_required)

print("\nOutput saved to:")
print(OUTPUT_FILE)

print("\nRISK-ENRICHED GRAPH CREATED")
