from fastapi import APIRouter, Query
from fastapi.responses import JSONResponse
from app.services.data_loader import load_all
from typing import Optional
import json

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

    vill = villages.copy()
    vill = vill.to_crs("EPSG:4326")
    filtered_gdf = filtered.copy()

    # spatial join — find which village each station belongs to
    try:
        joined = gpd.sjoin(
            filtered_gdf[["ph","geometry"]],
            vill[["geometry"]].reset_index().rename(columns={"index":"vill_idx"}),
            how="left",
            predicate="within"
        )

        # group by village index
        village_stats = (
            joined.groupby("vill_idx")["ph"]
            .agg(avg_ph="mean", station_count="count")
            .reset_index()
        )

        vill = vill.reset_index()
        vill = vill.rename(columns={"index":"vill_idx"})
        vill = vill.merge(village_stats, on="vill_idx", how="left")

    except Exception as e:
        print(f"Choropleth join error: {e}")
        vill["avg_ph"]        = float("nan")
        vill["station_count"] = 0

    vill["avg_ph"]        = vill["avg_ph"].fillna(-1).round(2)
    vill["station_count"] = vill["station_count"].fillna(0).astype(int)
    vill["category"]      = vill["avg_ph"].apply(
        lambda x: "None" if x < 0
        else "Acidic"   if x < 6.5
        else "Safe"     if x <= 8.5
        else "Alkaline"
    )

    return JSONResponse(content=json.loads(vill.to_json()))