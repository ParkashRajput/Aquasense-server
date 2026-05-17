from fastapi import APIRouter, Query
from fastapi.responses import JSONResponse
from app.services.data_loader import load_all, ALL_METRICS, STANDARDS
from typing import Optional
import json

router = APIRouter()


@router.get("/stations")
def get_stations(
    metric:    str           = Query("ph"),
    district:  Optional[str] = Query(None),
    risk:      Optional[str] = Query(None),   # Safe / Warning / Danger
):
    _, _, stations = load_all()

    filtered = stations.copy()

    if district:
        filtered = filtered[filtered["district"].str.lower() == district.lower()]

    if risk:
        risk_col = f"{metric}_status" if f"{metric}_status" in filtered.columns else "overall_risk"
        filtered = filtered[filtered[risk_col] == risk]

    # only include relevant columns to keep payload small
    keep = ["id", "location", "district", "lat", "lon", "overall_risk",
            metric, f"{metric}_status" if f"{metric}_status" in filtered.columns else "overall_risk"]
    keep = list(dict.fromkeys(keep))  # deduplicate while preserving order

    # also include geometry
    out = filtered[keep + ["geometry"]].copy()

    # add label/unit to properties
    std = STANDARDS.get(metric, {})
    geojson = json.loads(out.to_json())

    for feat in geojson["features"]:
        p = feat["properties"]
        p["metric"]       = metric
        p["metric_label"] = std.get("label", metric)
        p["unit"]         = std.get("unit", "")
        p["limit"]        = std.get("max")

    return JSONResponse(content=geojson)


@router.get("/stations/all")
def get_all_stations(
    district: Optional[str] = Query(None),
):
    """Returns all metrics for all stations — used for station detail panel."""
    _, _, stations = load_all()

    filtered = stations.copy()
    if district:
        filtered = filtered[filtered["district"].str.lower() == district.lower()]

    return JSONResponse(content=json.loads(filtered.to_json()))


@router.get("/boundary")
def get_boundary():
    boundary, _, _ = load_all()
    return JSONResponse(content=json.loads(boundary.to_json()))


@router.get("/metrics")
def get_metrics():
    """Returns all available metrics with their standards."""
    return JSONResponse(content=STANDARDS)