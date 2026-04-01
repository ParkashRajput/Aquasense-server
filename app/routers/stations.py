from fastapi import APIRouter, Query
from fastapi.responses import JSONResponse
from app.services.data_loader import load_all
from typing import Optional
import json
import geopandas as gpd
from app.services.spatial import assign_stations_to_villages

router = APIRouter()

@router.get("/stations")
def get_stations(
    ph_min:     float         = Query(0,    ge=0,  le=14),
    ph_max:     float         = Query(14,   ge=0,  le=14),
    categories: Optional[str] = Query(None),
):
    _, _, stations = load_all()

    filtered = stations[
        (stations["ph"] >= ph_min) &
        (stations["ph"] <= ph_max)
    ].copy()

    if categories:
        cat_list = [c.strip() for c in categories.split(",")]
        filtered = filtered[filtered["category"].isin(cat_list)]

    geojson = json.loads(
        filtered[["id","location","ph","category","lat","lon","geometry"]]
        .to_json()
    )
    return JSONResponse(content=geojson)


@router.get("/boundary")
def get_boundary():
    boundary, _, _ = load_all()
    return JSONResponse(content=json.loads(boundary.to_json()))


@router.get("/villages")
def get_villages():
    _, villages, _ = load_all()
    return JSONResponse(content=json.loads(villages.to_json()))

@router.get("/villages/choropleth")
def get_villages_choropleth(
    ph_min: float = Query(0,  ge=0, le=14),
    ph_max: float = Query(14, ge=0, le=14),
):
    _, villages, stations = load_all()

    filtered = stations[
        (stations["ph"] >= ph_min) &
        (stations["ph"] <= ph_max)
    ].copy()

    vill = assign_stations_to_villages(villages, filtered)

    matched = (vill["avg_ph"] > 0).sum()
    print(f"Choropleth: {matched}/{len(vill)} villages matched")

    return JSONResponse(content=json.loads(vill.to_json()))
    # return JSONResponse(content=json.loads(vill.to_json()))