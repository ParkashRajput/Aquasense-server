import geopandas as gpd
import pandas as pd
import numpy as np
from app.services.data_loader import STANDARDS, classify_metric


def compute_overview_stats(stations: gpd.GeoDataFrame) -> dict:
    if stations.empty:
        return {
            "total": 0, "districts": 0,
            "safe_count": 0, "warning_count": 0, "danger_count": 0,
            "safe_pct": 0, "avg_ph": 0, "avg_fluoride": 0,
            "avg_no3": 0, "avg_arsenic": 0, "avg_uranium": 0,
            "max_fluoride": 0, "max_arsenic": 0, "max_uranium": 0, "max_no3": 0,
        }

    total   = len(stations)
    safe    = int((stations["overall_risk"] == "Safe").sum())
    warning = int((stations["overall_risk"] == "Warning").sum())
    danger  = int((stations["overall_risk"] == "Danger").sum())

    def safe_avg(col):
        vals = pd.to_numeric(stations[col], errors="coerce").dropna()
        return round(float(vals.mean()), 2) if len(vals) else 0

    def safe_max(col):
        vals = pd.to_numeric(stations[col], errors="coerce").dropna()
        return round(float(vals.max()), 2) if len(vals) else 0

    return {
        "total":         total,
        "districts":     stations["district"].nunique(),
        "safe_count":    safe,
        "warning_count": warning,
        "danger_count":  danger,
        "safe_pct":      round((safe / total) * 100, 1),
        "avg_ph":        safe_avg("ph"),
        "avg_fluoride":  safe_avg("fluoride"),
        "avg_no3":       safe_avg("no3"),
        "avg_arsenic":   safe_avg("arsenic"),
        "avg_uranium":   safe_avg("uranium"),
        "max_fluoride":  safe_max("fluoride"),
        "max_arsenic":   safe_max("arsenic"),
        "max_uranium":   safe_max("uranium"),
        "max_no3":       safe_max("no3"),
    }


def compute_metric_stats(stations: gpd.GeoDataFrame, metric: str) -> dict:
    std   = STANDARDS.get(metric, {})
    label = std.get("label", metric)
    unit  = std.get("unit", "")
    limit = std.get("max")

    vals = pd.to_numeric(stations[metric], errors="coerce").dropna()

    if vals.empty:
        return {
            "metric": metric, "label": label, "unit": unit,
            "total": 0, "safe_count": 0, "warning_count": 0, "danger_count": 0,
            "safe_pct": 0, "avg": 0, "min_val": 0, "max_val": 0, "std": 0,
            "limit": limit, "standard": std.get("standard", ""),
        }

    total   = len(vals)
    cats    = vals.apply(lambda x: classify_metric(metric, x))
    safe    = int((cats == "Safe").sum())
    warning = int((cats == "Warning").sum())
    danger  = int((cats == "Danger").sum())

    return {
        "metric":        metric,
        "label":         label,
        "unit":          unit,
        "total":         total,
        "safe_count":    safe,
        "warning_count": warning,
        "danger_count":  danger,
        "safe_pct":      round((safe / total) * 100, 1),
        "avg":           round(float(vals.mean()), 3),
        "min_val":       round(float(vals.min()), 3),
        "max_val":       round(float(vals.max()), 3),
        "std":           round(float(vals.std()), 3),
        "limit":         limit,
        "standard":      std.get("standard", ""),
    }


def compute_district_stats(stations: gpd.GeoDataFrame, metric: str) -> list:
    """Per-district aggregation for a given metric."""
    results = []
    for district, group in stations.groupby("district"):
        vals = pd.to_numeric(group[metric], errors="coerce").dropna()
        if vals.empty:
            continue
        cats    = vals.apply(lambda x: classify_metric(metric, x))
        total   = len(vals)
        danger  = int((cats == "Danger").sum())
        warning = int((cats == "Warning").sum())
        safe    = int((cats == "Safe").sum())
        results.append({
            "district":     district,
            "count":        total,
            "avg":          round(float(vals.mean()), 2),
            "max":          round(float(vals.max()), 2),
            "min":          round(float(vals.min()), 2),
            "safe_count":   safe,
            "warning_count":warning,
            "danger_count": danger,
            "safe_pct":     round((safe / total) * 100, 1),
        })
    return sorted(results, key=lambda x: x["avg"], reverse=True)