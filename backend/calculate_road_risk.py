
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "output"

ROAD_FILE = OUTPUT_DIR / "cleaned_road_infrastructure.csv"
CONNECTIVITY_FILE = OUTPUT_DIR / "connectivity_findings.csv"
OUTPUT_FILE = OUTPUT_DIR / "road_risk_scores.csv"

# Fixed indicator weights: total = 100
WEIGHTS = {
    "road_exposure": 20,
    "pedestrian_infrastructure": 25,
    "lighting": 15,
    "surface": 15,
    "connectivity": 25
}

MIN_EVIDENCE_COVERAGE = 50


def is_missing(value):
    return pd.isna(value) or str(value).strip().lower() in [
        "", "nan", "none", "null"
    ]


def normalize_osm_id(value):
    if is_missing(value):
        return None

    try:
        return str(int(float(value)))
    except (ValueError, TypeError):
        return str(value).strip()


def is_yes(value):
    return str(value).strip().lower() in [
        "yes", "true", "1"
    ]


def get_road_exposure(row):
    highway = str(row.get("highway_type", "")).strip().lower()

    highway_scores = {
        "trunk": 20,
        "trunk_link": 20,
        "primary": 18,
        "primary_link": 18,
        "secondary": 15,
        "secondary_link": 15,
        "tertiary": 12,
        "tertiary_link": 12,
        "residential": 7,
        "unclassified": 7,
        "living_street": 4,
        "service": 5,
        "track": 5,
        "footway": 0,
        "pedestrian": 0,
        "steps": 0,
        "path": 0,
        "cycleway": 0,
        "bridleway": 0
    }

    if highway not in highway_scores:
        return None, "Road exposure unavailable"

    score = highway_scores[highway]
    reason = f"Road type: {highway} ({score}/20)"

    # Speed is incorporated within the same 20-point indicator.
    # It does not add another weight.
    maxspeed = row.get("maxspeed")

    if not is_missing(maxspeed):
        try:
            speed = float(maxspeed)

            if speed <= 30:
                speed_score = 5
            elif speed <= 40:
                speed_score = 8
            elif speed <= 60:
                speed_score = 12
            elif speed <= 80:
                speed_score = 16
            else:
                speed_score = 20

            score = max(score, speed_score)
            reason += f"; recorded speed limit: {speed:g} km/h"

        except (ValueError, TypeError):
            reason += "; speed value could not be interpreted"

    return score, reason


def get_pedestrian_risk(row):
    pedestrian_way = row.get("is_pedestrian_way")
    sidewalk = str(row.get("sidewalk", "")).strip().lower()

    if is_yes(pedestrian_way):
        return 0, "Mapped pedestrian-way type"

    if sidewalk in ["yes", "both", "left", "right", "separate"]:
        return 0, "Sidewalk recorded"

    if sidewalk == "no":
        return 25, "OSM records no sidewalk"

    return None, "Pedestrian infrastructure information unavailable"


def get_lighting_risk(row):
    lit = str(row.get("lit", "")).strip().lower()

    if lit == "no":
        return 15, "OSM records no lighting"

    if lit == "yes":
        return 0, "Lighting recorded"

    return None, "Lighting information unavailable"


def get_surface_risk(row):
    surface = str(row.get("surface", "")).strip().lower()

    surface_scores = {
        "mud": 15,
        "sand": 15,
        "dirt": 15,
        "ground": 15,
        "unpaved": 12,
        "gravel": 12,
        "compacted": 8,
        "paving_stones": 4,
        "asphalt": 0,
        "concrete": 0,
        "paved": 0
    }

    if surface not in surface_scores:
        return None, "Surface information unavailable"

    return surface_scores[surface], f"Recorded surface: {surface}"


def get_connectivity_risk(osm_id, connectivity_map):
    finding = connectivity_map.get(osm_id)

    if finding is None:
        return None, "Connectivity not verified"

    finding_text = str(finding).lower()

    if "potential pedestrian connectivity gap" in finding_text:
        return 15, "Potential pedestrian connectivity gap"

    if "verified disconnected" in finding_text:
        return 25, "Verified disconnected segment"

    if "verified connected" in finding_text:
        return 0, "Connectivity verified"

    return None, "Connectivity requires verification"


def get_access_status(row):
    access = str(row.get("access", "")).strip().lower()
    foot = str(row.get("foot", "")).strip().lower()

    restricted = access in ["private", "no"]

    if restricted and foot == "yes":
        return "Conflicting Tags"

    if restricted:
        return "Restricted (OSM tag)"

    if foot == "yes":
        return "Pedestrian access indicated"

    if access == "permissive":
        return "Permissive access indicated"

    if access == "yes":
        return "General access indicated"

    return "Unverified"


def get_risk_alerts(row, connectivity_map):
    alerts = []

    osm_id = normalize_osm_id(row.get("osm_id"))
    access = str(row.get("access", "")).strip().lower()
    foot = str(row.get("foot", "")).strip().lower()
    sidewalk = str(row.get("sidewalk", "")).strip().lower()
    lit = str(row.get("lit", "")).strip().lower()
    surface = str(row.get("surface", "")).strip().lower()

    finding = connectivity_map.get(osm_id)

    if finding and "potential pedestrian connectivity gap" in str(finding).lower():
        alerts.append("Potential pedestrian connectivity gap - field verification required")

    if access in ["private", "no"] and foot == "yes":
        alerts.append("Conflicting access and foot tags - verify on site")
    elif access in ["private", "no"]:
        alerts.append("Restricted access indicated by OSM - verify before routing")

    if sidewalk == "no":
        alerts.append("No sidewalk recorded by OSM")

    if lit == "no":
        alerts.append("No lighting recorded by OSM")

    if surface in ["mud", "sand", "dirt", "ground", "unpaved", "gravel"]:
        alerts.append("Surface condition requires physical inspection")

    if surface == "compacted":
        alerts.append("Compacted surface recorded - condition requires inspection")

    return alerts


def classify_risk(score, evidence_coverage):
    if evidence_coverage < MIN_EVIDENCE_COVERAGE:
        return "Insufficient Data"

    if score <= 30:
        return "Low"
    elif score <= 60:
        return "Medium"
    else:
        return "High"


def classify_evidence_coverage(coverage):
    if coverage >= 75:
        return "High"
    elif coverage >= 50:
        return "Medium"
    return "Low"


def main():
    print("Loading road dataset...")

    df = pd.read_csv(ROAD_FILE)

    # Build connectivity lookup using OSM IDs.
    connectivity_map = {}

    if CONNECTIVITY_FILE.exists():
        connectivity_df = pd.read_csv(CONNECTIVITY_FILE)

        for _, row in connectivity_df.iterrows():
            osm_id = normalize_osm_id(row.get("footway_osm_id"))
            if osm_id:
                connectivity_map[osm_id] = row.get("finding", "")

    print("Calculating risk intelligence...")

    results = []

    for _, row in df.iterrows():
        osm_id = normalize_osm_id(row.get("osm_id"))

        indicators = {
            "road_exposure": get_road_exposure(row),
            "pedestrian_infrastructure": get_pedestrian_risk(row),
            "lighting": get_lighting_risk(row),
            "surface": get_surface_risk(row),
            "connectivity": get_connectivity_risk(
                osm_id, connectivity_map
            )
        }

        weighted_score = 0
        known_weight = 0
        reasons = []

        for indicator, (score, reason) in indicators.items():
            if score is not None:
                weight = WEIGHTS[indicator]
                weighted_score += weight * (score / weight)
                known_weight += weight

            if reason:
                reasons.append(reason)

        if known_weight > 0:
            risk_score = (weighted_score / known_weight) * 100
        else:
            risk_score = None

        evidence_coverage = known_weight

        if risk_score is not None:
            risk_score = round(risk_score, 2)
            risk_category = classify_risk(
                risk_score, evidence_coverage
            )
        else:
            risk_category = "Insufficient Data"

        alerts = get_risk_alerts(row, connectivity_map)

        access_status = get_access_status(row)

        results.append({
            "risk_score": risk_score,
            "risk_category": risk_category,
            "evidence_coverage_pct": evidence_coverage,
            "data_confidence": classify_evidence_coverage(
                evidence_coverage
            ),
            "access_status": access_status,
            "risk_alerts": (
                " | ".join(alerts)
                if alerts else "No alert triggered by current rules"
            ),
            "field_verification_required": (
                "Yes" if alerts else "Not flagged by current rules"
            ),
            "risk_reasons": " | ".join(reasons)
        })

    result_df = pd.DataFrame(results)

    final_df = pd.concat(
        [df.reset_index(drop=True), result_df],
        axis=1
    )

    final_df.to_csv(OUTPUT_FILE, index=False)

    print("\n===== ROAD RISK INTELLIGENCE REPORT =====")
    print("Total road segments:", len(final_df))

    print("\nRisk category distribution:")
    print(final_df["risk_category"].value_counts())

    print("\nAccess status distribution:")
    print(final_df["access_status"].value_counts())

    print("\nEvidence coverage levels:")
    print(final_df["data_confidence"].value_counts())

    print("\nField verification flags:")
    print(final_df["field_verification_required"].value_counts())

    print("\nSegments with risk alerts:",
          (final_df["risk_alerts"] !=
           "No alert triggered by current rules").sum())

    print("\nOutput saved to:")
    print(OUTPUT_FILE)


if __name__ == "__main__":
    main()
