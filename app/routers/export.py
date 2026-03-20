from fastapi import APIRouter, Query
from fastapi.responses import StreamingResponse
from app.services.data_loader import load_all
from typing import Optional
import io

router = APIRouter()

@router.get("/export/csv")
def export_csv(
    ph_min:     float         = Query(0,  ge=0, le=14),
    ph_max:     float         = Query(14, ge=0, le=14),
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

    csv_data = filtered[["id","location","ph","category","lat","lon"]]\
        .to_csv(index=False)

    return StreamingResponse(
        io.StringIO(csv_data),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=hisar_water_quality.csv"}
    )
    
@router.get("/export/geojson")
def export_geojson(
    ph_min:     float         = Query(0,  ge=0, le=14),
    ph_max:     float         = Query(14, ge=0, le=14),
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

    return JSONResponse(
        content=json.loads(
            filtered[["id","location","ph","category","lat","lon","geometry"]].to_json()
        ),
        headers={"Content-Disposition": "attachment; filename=hisar_stations.geojson"}
    )