from fastapi import APIRouter, Query
from fastapi.responses import StreamingResponse, JSONResponse
from app.services.data_loader import load_all
from typing import Optional
import io
import json

router = APIRouter()

ALL_COLS = [
    "id","state","district","location","year","lat","lon",
    "ph","ec","co3","hco3","cl","fluoride","so4","no3","po4",
    "hardness","ca","mg","na","k","fe","arsenic","uranium",
    "overall_risk",
]


@router.get("/export/csv")
def export_csv(
    district: Optional[str] = Query(None),
    metric:   Optional[str] = Query(None),
):
    _, _, stations = load_all()
    filtered = stations.copy()
    if district:
        filtered = filtered[filtered["district"].str.lower() == district.lower()]

    cols = [c for c in ALL_COLS if c in filtered.columns]
    csv  = filtered[cols].to_csv(index=False)

    fname = f"haryana_wq{'_' + district if district else ''}{'_' + metric if metric else ''}.csv"
    return StreamingResponse(
        io.StringIO(csv),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename={fname}"},
    )


@router.get("/export/geojson")
def export_geojson(
    district: Optional[str] = Query(None),
):
    _, _, stations = load_all()
    filtered = stations.copy()
    if district:
        filtered = filtered[filtered["district"].str.lower() == district.lower()]

    return JSONResponse(
        content=json.loads(filtered.to_json()),
        headers={"Content-Disposition": "attachment; filename=haryana_stations.geojson"},
    )