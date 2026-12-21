
import pandas as pd
import geopandas as gpd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
OUTPUT = BASE_DIR / "output"

INPUT_FILE = OUTPUT / "road_infrastructure.csv"
OUTPUT_FILE = OUTPUT / "cleaned_road_infrastructure.csv"

print("Reading road infrastructure CSV...")

df = pd.read_csv(INPUT_FILE)

# Clean text fields without replacing missing values
text_columns = [
    "road_name", "highway_type", "surface",
    "lit", "sidewalk", "foot", "bicycle",
    "oneway", "access", "bridge", "tunnel"
]

for col in text_columns:
    if col in df.columns:
        df[col] = df[col].astype("string").str.strip()
        df[col] = df[col].replace("", pd.NA)

# Unique ID for each individual segment
df.insert(
    0,
    "segment_id",
    [f"VNIT_SEG_{i:05d}" for i in range(1, len(df) + 1)]
)

# Standardize highway categories
df["highway_type"] = df["highway_type"].str.lower()

# Identify pedestrian-oriented infrastructure
pedestrian_types = [
    "footway", "path", "steps",
    "pedestrian", "cycleway", "bridleway"
]
df["is_pedestrian_way"] = (
    df["highway_type"].isin(pedestrian_types)
).fillna(False)

# Categorize infrastructure (not risk level)
arterial_types = [
    "motorway", "trunk", "primary",
    "secondary", "tertiary"
]

local_types = [
    "residential", "living_street",
    "service", "unclassified"
]

df["road_category"] = "other"
df.loc[df["highway_type"].isin(arterial_types),
       "road_category"] = "arterial"

df.loc[df["highway_type"].isin(local_types),
       "road_category"] = "local"

df.loc[df["is_pedestrian_way"],
       "road_category"] = "pedestrian"

# Calculate segment length from WKT geometry
print("Calculating road segment lengths...")

geometry = gpd.GeoSeries.from_wkt(
    df["geometry"],
    crs="EPSG:4326"
)

geometry_metric = geometry.to_crs(epsg=32644)

df["segment_length_m"] = geometry_metric.length.round(2)

# Data completeness: available infrastructure attributes

# Overall data completeness (all 10 selected OSM attributes)
attribute_columns = [
    "lanes", "oneway", "surface", "lit",
    "sidewalk", "foot", "bicycle",
    "maxspeed", "width", "access"
]

available_columns = [
    c for c in attribute_columns if c in df.columns
]

df["available_attributes"] = (
    df[available_columns].notna().sum(axis=1)
)

df["attribute_completeness_pct"] = (
    df["available_attributes"] /
    len(available_columns) * 100
).round(1)


# Category-specific relevant attributes
category_attributes = {
    "arterial": [
        "lanes", "oneway", "surface",
        "lit", "maxspeed", "width", "access"
    ],

    "local": [
        "oneway", "surface", "lit",
        "sidewalk", "maxspeed", "access"
    ],

    "pedestrian": [
        "surface", "lit", "foot",
        "bicycle", "access"
    ],

    "other": [
        "surface", "lit", "foot",
        "bicycle", "access"
    ]
}


def calculate_category_completeness(row):
    relevant = category_attributes.get(
        row["road_category"],
        attribute_columns
    )

    relevant = [
        col for col in relevant
        if col in df.columns
    ]

    if not relevant:
        return 0.0

    available = row[relevant].notna().sum()

    return round(
        (available / len(relevant)) * 100, 1
    )


df["category_completeness_pct"] = df.apply(
    calculate_category_completeness,
    axis=1
)


# Initial category-aware data quality classification
def classify_quality(completeness):
    if completeness >= 50:
        return "High"
    elif completeness >= 20:
        return "Medium"
    else:
        return "Low"


df["data_quality"] = df[
    "category_completeness_pct"
].apply(classify_quality)


# Save cleaned CSV
df.to_csv(OUTPUT_FILE, index=False)


print("\n===== CLEANING COMPLETED =====")
print("Total segments:", len(df))
print("Unique segment IDs:", df["segment_id"].nunique())

print("\nRoad categories:")
print(df["road_category"].value_counts())

print("\nPedestrian ways:", df["is_pedestrian_way"].sum())

print("\nAverage segment length:",
      round(df["segment_length_m"].mean(), 2), "metres")

print("\nAverage attribute completeness:",
      round(df["attribute_completeness_pct"].mean(), 2), "%")

print("\nSaved:", OUTPUT_FILE)
