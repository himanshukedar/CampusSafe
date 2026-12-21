
import os
from pathlib import Path
from itertools import combinations

import networkx as nx
import pandas as pd
import json
from datetime import datetime
from uuid import uuid4

from pydantic import BaseModel, Field

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

from shapely import wkt
from shapely.geometry import mapping


# --------------------------------------------------
# PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "output"

RISK_FILE = OUTPUT_DIR / "road_risk_scores.csv"
GRAPH_FILE = OUTPUT_DIR / "risk_enriched_walk_graph.graphml"
PROJECT_DIR = BASE_DIR.parent

CAMPUS_GEOJSON_FILE = (
    PROJECT_DIR / "frontend" / "public" / "data" / "campus.geojson"
)

# --------------------------------------------------
# APPLICATION
# --------------------------------------------------

app = FastAPI(
    title="Campus Safety Intelligence API",
    description="VNIT campus road safety and risk intelligence backend",
    version="2.0.0",
)

_env_origins = os.getenv("ALLOWED_ORIGINS", "")
ALLOWED_ORIGINS = [
    origin.strip().rstrip("/")
    for origin in _env_origins.split(",")
    if origin.strip()
] or [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials="*" not in ALLOWED_ORIGINS,
    allow_methods=["*"],
    allow_headers=["*"],
)


# --------------------------------------------------
# LOAD RISK DATA
# --------------------------------------------------

if not RISK_FILE.exists():
    raise FileNotFoundError(f"Risk dataset not found: {RISK_FILE}")

risk_df = pd.read_csv(RISK_FILE)

risk_df["risk_score"] = pd.to_numeric(
    risk_df["risk_score"], errors="coerce"
)

risk_df["segment_length_m"] = pd.to_numeric(
    risk_df["segment_length_m"], errors="coerce"
)


# --------------------------------------------------
# ROUTE LOCATIONS
# --------------------------------------------------

ROUTE_LOCATIONS = {
    "main_gate": {
        "name": "VNIT Main Gate",
        "node": "8129291587",
        "snap_distance_m": 28.41,
    },
    "girls_hostel": {
        "name": "VNIT Girls Hostel",
        "node": "12082297377",
        "snap_distance_m": 39.22,
    },
    "bajaj_nagar_gate": {
        "name": "VNIT Bajaj Nagar Gate",
        "node": "7274261868",
        "snap_distance_m": 12.60,
    },
    "north_gate": {
        "name": "VNIT North Gate",
        "node": "297474849",
        "snap_distance_m": 0.13,
    },
}


# --------------------------------------------------
# BUILD ROUTING GRAPH
# --------------------------------------------------

def build_route_graph():

    if not GRAPH_FILE.exists():
        return None

    original_graph = nx.read_graphml(GRAPH_FILE)

    route_graph = nx.MultiGraph()

    route_graph.add_nodes_from(
        original_graph.nodes(data=True)
    )

    allowed_access = {
        "Pedestrian access indicated",
        "Permissive access indicated",
        "Unverified",
    }

    if original_graph.is_multigraph():
        edges = original_graph.edges(
            keys=True,
            data=True
        )
    else:
        edges = [
            (u, v, 0, data)
            for u, v, data in original_graph.edges(data=True)
        ]

    for u, v, key, data in edges:

        access_status = data.get(
            "access_status", "Unknown"
        )

        if access_status not in allowed_access:
            continue

        try:
            length = float(data.get("length", 0))

            if length <= 0:
                continue

            raw_score = data.get("risk_score")

            try:
                risk_score = float(raw_score)
                risk_score = max(0, min(100, risk_score))
            except (ValueError, TypeError):
                risk_score = None

            # Missing score gets a conservative routing penalty.
            routing_score = (
                risk_score if risk_score is not None else 100.0
            )

            edge_data = data.copy()

            edge_data["length"] = length
            edge_data["risk_score"] = risk_score

            # Distance-weighted recorded risk score.
            edge_data["risk_cost"] = (
                length * routing_score / 100.0
            )

            edge_data["access_status"] = access_status

            route_graph.add_edge(
                u,
                v,
                key=key,
                **edge_data
            )

        except (ValueError, TypeError, KeyError):
            continue

    return route_graph


route_graph = build_route_graph()


# --------------------------------------------------
# HELPER
# --------------------------------------------------

def clean_value(value):

    if pd.isna(value):
        return None

    if hasattr(value, "item"):
        return value.item()

    return value


# --------------------------------------------------
# ROUTE CALCULATION
# --------------------------------------------------

def calculate_route(source, destination, weight):

    if route_graph is None:
        raise HTTPException(
            status_code=503,
            detail="Routing graph is unavailable."
        )

    if source not in ROUTE_LOCATIONS:
        raise HTTPException(
            status_code=400,
            detail="Invalid source location."
        )

    if destination not in ROUTE_LOCATIONS:
        raise HTTPException(
            status_code=400,
            detail="Invalid destination location."
        )

    if source == destination:
        raise HTTPException(
            status_code=400,
            detail="Source and destination cannot be the same."
        )

    source_node = ROUTE_LOCATIONS[source]["node"]
    destination_node = ROUTE_LOCATIONS[destination]["node"]

    if source_node not in route_graph:
        raise HTTPException(
            status_code=404,
            detail="Source node is missing from the routing graph."
        )

    if destination_node not in route_graph:
        raise HTTPException(
            status_code=404,
            detail="Destination node is missing from the routing graph."
        )

    try:

        path = nx.shortest_path(
            route_graph,
            source=source_node,
            target=destination_node,
            weight=weight,
        )

    except nx.NetworkXNoPath:

        return None

    total_distance = 0.0
    total_risk_cost = 0.0

    confirmed_edges = 0
    unverified_edges = 0

    risk_scores = []
    coordinates = []

    route_segments = []

    for node in path:

        node_data = route_graph.nodes[node]

        lon = float(node_data["x"])
        lat = float(node_data["y"])

        coordinates.append([lon, lat])

    for u, v in zip(path[:-1], path[1:]):

        edge_options = route_graph.get_edge_data(u, v)

        selected_edge = min(
            edge_options.values(),
            key=lambda edge: float(edge[weight])
        )

        length = float(selected_edge["length"])
        risk_cost = float(selected_edge["risk_cost"])

        score = selected_edge.get("risk_score")

        access = selected_edge.get(
            "access_status", "Unknown"
        )

        risk_category = selected_edge.get(
            "risk_category", "Unknown"
        )

        evidence = selected_edge.get(
            "evidence_coverage_pct"
        )

        try:
            evidence = float(evidence)
        except (ValueError, TypeError):
            evidence = None

        total_distance += length
        total_risk_cost += risk_cost

        if access in {
            "Pedestrian access indicated",
            "Permissive access indicated",
        }:
            confirmed_edges += 1

        elif access == "Unverified":
            unverified_edges += 1

        if score is not None:
            risk_scores.append((score, length))

        route_segments.append({
            "from_node": u,
            "to_node": v,
            "distance_m": round(length, 2),
            "risk_score": score,
            "risk_category": risk_category,
            "access_status": access,
            "evidence_coverage_pct": evidence,
        })

    average_risk = None

    if risk_scores and total_distance > 0:
        average_risk = sum(
            score * length
            for score, length in risk_scores
        ) / sum(
            length for score, length in risk_scores
        )

    provisional = unverified_edges > 0

    return {
        "source": ROUTE_LOCATIONS[source]["name"],
        "destination": ROUTE_LOCATIONS[destination]["name"],

        "distance_m": round(total_distance, 2),

        "risk_cost": round(total_risk_cost, 2),

        "average_recorded_risk_score": (
            round(average_risk, 2)
            if average_risk is not None else None
        ),

        "estimated_walk_minutes": round(
            total_distance / 80
        ),

        "node_count": len(path),

        "confirmed_edges": confirmed_edges,
        "unverified_edges": unverified_edges,

        "classification": (
            "PROVISIONAL - FIELD VERIFICATION REQUIRED"
            if provisional
            else "ACCESS INDICATED BY OSM TAGS"
        ),

        "field_verification_required": provisional,

        "risk_score_note": (
            "Recorded edge risk scores are model outputs, not "
            "field-verified safety measurements. Edges with "
            "insufficient data require cautious interpretation."
        ),

        "segments": route_segments,

        "geometry": {
            "type": "LineString",
            "coordinates": coordinates,
        },
    }


# --------------------------------------------------
# HEALTH CHECK
# --------------------------------------------------

@app.get("/api/health")
@app.get("/api/health")
def health_check():

    return {
        "status": "healthy",
        "message": "Campus Safety Intelligence API is running",

        "dataset_loaded": RISK_FILE.exists(),
        "total_segments": len(risk_df),

        "graph_available": GRAPH_FILE.exists(),
        "routing_available": route_graph is not None,

        "campus_geojson_available": CAMPUS_GEOJSON_FILE.exists(),
    }


# --------------------------------------------------
# DASHBOARD SUMMARY
# --------------------------------------------------

@app.get("/api/dashboard/summary")
def dashboard_summary():

    valid_scores = risk_df["risk_score"].dropna()

    category_counts = (
        risk_df["risk_category"]
        .fillna("Unknown")
        .value_counts()
        .to_dict()
    )

    access_counts = (
        risk_df["access_status"]
        .fillna("Unknown")
        .value_counts()
        .to_dict()
    )

    verification_count = (
        risk_df["field_verification_required"]
        .astype(str)
        .str.strip()
        .str.lower()
        .eq("yes")
        .sum()
    )

    return {
        "total_segments": len(risk_df),
        "average_risk_score": (
            round(float(valid_scores.mean()), 2)
            if not valid_scores.empty else None
        ),
        "risk_categories": category_counts,
        "access_status": access_counts,
        "field_verification_required": int(verification_count),
    }


# --------------------------------------------------
# ROAD RISK SEGMENTS
# --------------------------------------------------

@app.get("/api/risks/segments")
def get_risk_segments(
    category: str | None = None,
    limit: int = Query(default=100, ge=1, le=5000),
):

    data = risk_df.copy()

    if category:
        data = data[
            data["risk_category"].str.lower() == category.lower()
        ]

    data = data.head(limit)

    records = data.drop(
        columns=["geometry"],
        errors="ignore"
    )

    return {
        "count": len(records),
        "segments": records.astype(object)
        .where(pd.notna(records), None)
        .to_dict(orient="records"),
    }


# --------------------------------------------------
# ROAD GEOJSON
# --------------------------------------------------

@app.get("/api/map/roads")
def get_road_geojson():

    features = []

    for _, row in risk_df.iterrows():

        geometry_value = row.get("geometry")

        if not isinstance(geometry_value, str):
            continue

        try:
            geometry = wkt.loads(geometry_value)

            if geometry.is_empty:
                continue

            properties = {
                column: clean_value(row[column])
                for column in risk_df.columns
                if column != "geometry"
            }

            features.append({
                "type": "Feature",
                "geometry": mapping(geometry),
                "properties": properties,
            })

        except Exception:
            continue

    return {
        "type": "FeatureCollection",
        "features": features,
    }


# --------------------------------------------------
# ROUTE LOCATIONS API
# --------------------------------------------------

@app.get("/api/routes/locations")
def get_route_locations():

    return {
        "count": len(ROUTE_LOCATIONS),
        "locations": [
            {
                "id": key,
                "name": value["name"],
                "snap_distance_m": value["snap_distance_m"],
                "node_available": (
                    route_graph is not None
                    and value["node"] in route_graph
                ),
            }
            for key, value in ROUTE_LOCATIONS.items()
        ],
    }


# --------------------------------------------------
# ROUTE PLANNER API
# --------------------------------------------------

@app.get("/api/routes/calculate")
def calculate_routes(
    source: str,
    destination: str,
):

    shortest_route = calculate_route(
        source,
        destination,
        "length"
    )

    lowest_risk_route = calculate_route(
        source,
        destination,
        "risk_cost"
    )

    if shortest_route is None and lowest_risk_route is None:
        raise HTTPException(
            status_code=404,
            detail="No connected route exists between these locations."
        )

    return {
        "source": source,
        "destination": destination,

        "shortest_route": shortest_route,

        "lowest_risk_route": lowest_risk_route,

        "routing_note": (
            "Routes using unverified access edges are provisional. "
            "They must not be interpreted as verified safe routes."
        ),
    }
# --------------------------------------------------
# HAZARD REPORTS API
# --------------------------------------------------

HAZARD_DATA_DIR = BASE_DIR / "data"
HAZARD_DATA_DIR.mkdir(parents=True, exist_ok=True)

HAZARD_FILE = HAZARD_DATA_DIR / "hazard_reports.json"


class HazardReportCreate(BaseModel):
    title: str = Field(min_length=3, max_length=150)
    location: str = Field(min_length=2, max_length=200)
    category: str
    severity: str
    description: str = ""


class HazardStatusUpdate(BaseModel):
    status: str


def load_hazard_reports():

    if not HAZARD_FILE.exists():
        return []

    try:
        with open(HAZARD_FILE, "r", encoding="utf-8") as file:
            return json.load(file)
    except (json.JSONDecodeError, OSError):
        return []


def save_hazard_reports(reports):

    with open(HAZARD_FILE, "w", encoding="utf-8") as file:
        json.dump(reports, file, indent=4)


@app.get("/api/hazards")
def get_hazard_reports():

    reports = load_hazard_reports()

    return {
        "count": len(reports),
        "reports": reports
    }


@app.post("/api/hazards", status_code=201)
def create_hazard_report(report: HazardReportCreate):

    if report.severity not in ["Low", "Medium", "High"]:
        raise HTTPException(
            status_code=400,
            detail="Invalid severity."
        )

    allowed_categories = [
        "Infrastructure",
        "Lighting",
        "Environmental",
        "Traffic",
        "Other"
    ]

    if report.category not in allowed_categories:
        raise HTTPException(
            status_code=400,
            detail="Invalid category."
        )

    reports = load_hazard_reports()

    new_report = {
        "id": f"HZ-{uuid4().hex[:8].upper()}",
        "title": report.title.strip(),
        "location": report.location.strip(),
        "category": report.category,
        "severity": report.severity,
        "description": report.description.strip(),
        "status": "Pending",
        "date": datetime.now().strftime("%d %b %Y")
    }

    reports.insert(0, new_report)

    save_hazard_reports(reports)

    return {
        "message": "Hazard report submitted successfully.",
        "report": new_report
    }


@app.patch("/api/hazards/{report_id}/status")
def update_hazard_status(
    report_id: str,
    update: HazardStatusUpdate
):

    allowed_statuses = [
        "Pending",
        "In Progress",
        "Resolved"
    ]

    if update.status not in allowed_statuses:
        raise HTTPException(
            status_code=400,
            detail="Invalid report status."
        )

    reports = load_hazard_reports()

    for report in reports:

        if report["id"] == report_id:

            report["status"] = update.status

            save_hazard_reports(reports)

            return {
                "message": "Hazard status updated.",
                "report": report
            }

    raise HTTPException(
        status_code=404,
        detail="Hazard report not found."
    )