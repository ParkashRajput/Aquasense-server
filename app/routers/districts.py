from fastapi import APIRouter, Query
from fastapi.responses import JSONResponse
from app.services.data_loader import load_all
from app.services.spatial import compute_district_choropleth
from typing import Optional
import json

router = APIRouter()


@router.get("/districts")
def get_districts():
    """Plain district boundaries."""
    _, districts, _ = load_all()
    return JSONResponse(content=json.loads(districts.to_json()))


@router.get("/districts/choropleth")
def get_district_choropleth(
    metric:   str           = Query("ph"),
    district: Optional[str] = Query(None),
):
    """
    District boundaries colored by average value of `metric`.
    Optionally filter to a single district.
    """
    _, districts, stations = load_all()

    filtered_stations = stations.copy()
    if district:
        filtered_stations = filtered_stations[
            filtered_stations["district"].str.lower() == district.lower()
        ]

    result = compute_district_choropleth(districts, filtered_stations, metric)

    # add metric metadata to each feature
    geojson = json.loads(result.to_json())
    for feat in geojson["features"]:
        p = feat["properties"]
        p["district_name"] = p.get("NAME_2") or p.get("name") or "Unknown"
        p["metric"]        = metric

    return JSONResponse(content=geojson)


@router.get("/districts/stats")
def get_all_district_stats(
    metric: str = Query("ph"),
):
    """Per-district stats table for a given metric."""
    from app.services.stats import compute_district_stats
    _, _, stations = load_all()
    return compute_district_stats(stations, metric)