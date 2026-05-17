from pathlib import Path
from functools import lru_cache
import geopandas as gpd
import pandas as pd
from dotenv import load_dotenv
import os

load_dotenv()

DATA_DIR = Path(os.getenv("DATA_DIR", "./data"))

# ── District name mapping: CSV name → GADM NAME_2 ──
DISTRICT_NAME_MAP = {
    "Gurugram":     "Gurgaon",
    "Charkhi Dadri": None,   # not in GADM, will be unmatched
    "Mewat":        "Mewat",
}

# ── BIS / WHO standards per parameter ──
STANDARDS = {
    "ph":       {"min": 6.5,  "max": 8.5,    "unit": "",        "label": "pH",             "standard": "BIS 10500"},
    "ec":       {"min": None, "max": 1500,    "unit": "µS/cm",   "label": "Conductivity",   "standard": "BIS 10500"},
    "fluoride": {"min": None, "max": 1.5,     "unit": "mg/L",    "label": "Fluoride",       "standard": "WHO"},
    "no3":      {"min": None, "max": 45,      "unit": "mg/L",    "label": "Nitrate",        "standard": "BIS 10500"},
    "hardness": {"min": None, "max": 600,     "unit": "mg/L",    "label": "Total Hardness", "standard": "BIS 10500"},
    "cl":       {"min": None, "max": 500,     "unit": "mg/L",    "label": "Chloride",       "standard": "BIS 10500"},
    "so4":      {"min": None, "max": 400,     "unit": "mg/L",    "label": "Sulphate",       "standard": "BIS 10500"},
    "fe":       {"min": None, "max": 0.3,     "unit": "ppm",     "label": "Iron",           "standard": "BIS 10500"},
    "arsenic":  {"min": None, "max": 10,      "unit": "ppb",     "label": "Arsenic",        "standard": "WHO"},
    "uranium":  {"min": None, "max": 30,      "unit": "ppb",     "label": "Uranium",        "standard": "WHO"},
    "co3":      {"min": None, "max": None,    "unit": "mg/L",    "label": "Carbonate",      "standard": "BIS 10500"},
    "hco3":     {"min": None, "max": None,    "unit": "mg/L",    "label": "Bicarbonate",    "standard": "BIS 10500"},
    "po4":      {"min": None, "max": None,    "unit": "mg/L",    "label": "Phosphate",      "standard": "BIS 10500"},
    "ca":       {"min": None, "max": 200,     "unit": "mg/L",    "label": "Calcium",        "standard": "BIS 10500"},
    "mg":       {"min": None, "max": 100,     "unit": "mg/L",    "label": "Magnesium",      "standard": "BIS 10500"},
    "na":       {"min": None, "max": 200,     "unit": "mg/L",    "label": "Sodium",         "standard": "BIS 10500"},
    "k":        {"min": None, "max": None,    "unit": "mg/L",    "label": "Potassium",      "standard": "BIS 10500"},
}

ALL_METRICS = list(STANDARDS.keys())

NUMERIC_METRICS = [
    "ph", "ec", "co3", "hco3", "cl", "fluoride",
    "so4", "no3", "po4", "hardness", "ca", "mg",
    "na", "k", "fe", "arsenic", "uranium",
]


def classify_metric(metric: str, value: float) -> str:
    """Classify a value as Safe, Warning, or Danger based on BIS/WHO standards."""
    if value is None:
        return "Unknown"
    std = STANDARDS.get(metric, {})
    lo  = std.get("min")
    hi  = std.get("max")

    if metric == "ph":
        if value < 6.5 or value > 8.5: return "Danger"
        if value < 6.8 or value > 8.2: return "Warning"
        return "Safe"

    if hi is not None:
        if value > hi * 1.5: return "Danger"
        if value > hi:       return "Warning"

    return "Safe"


@lru_cache(maxsize=1)
def load_all():
    boundary = gpd.read_file(DATA_DIR / "haryana_boundary.geojson").to_crs("EPSG:4326")
    districts = gpd.read_file(DATA_DIR / "haryana_districts.geojson").to_crs("EPSG:4326")
    stations  = gpd.read_file(DATA_DIR / "haryana_stations.geojson").to_crs("EPSG:4326")

    # ensure numeric columns
    for col in NUMERIC_METRICS:
        if col in stations.columns:
            stations[col] = pd.to_numeric(stations[col], errors="coerce")

    # add risk classification for key metrics
    stations["ph_status"]       = stations["ph"].apply(lambda x: classify_metric("ph", x))
    stations["fluoride_status"] = stations["fluoride"].apply(lambda x: classify_metric("fluoride", x))
    stations["no3_status"]      = stations["no3"].apply(lambda x: classify_metric("no3", x))
    stations["arsenic_status"]  = stations["arsenic"].apply(lambda x: classify_metric("arsenic", x))
    stations["uranium_status"]  = stations["uranium"].apply(lambda x: classify_metric("uranium", x))
    stations["hardness_status"] = stations["hardness"].apply(lambda x: classify_metric("hardness", x))
    stations["ec_status"]       = stations["ec"].apply(lambda x: classify_metric("ec", x))

    # overall risk — worst of all metrics
    def overall_risk(row):
        statuses = [
            row.get("ph_status"), row.get("fluoride_status"),
            row.get("no3_status"), row.get("arsenic_status"),
            row.get("uranium_status"), row.get("hardness_status"),
        ]
        if "Danger"  in statuses: return "Danger"
        if "Warning" in statuses: return "Warning"
        return "Safe"

    stations["overall_risk"] = stations.apply(overall_risk, axis=1)

    return boundary, districts, stations