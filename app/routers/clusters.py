from fastapi import APIRouter, Query
from fastapi.responses import JSONResponse
from app.services.data_loader import load_all
from app.services.spatial import compute_clusters
import json

router = APIRouter()

@router.get("/clusters")
def get_clusters(
    ph_min: float = Query(0,  ge=0, le=14),
    ph_max: float = Query(14, ge=0, le=14),
):
    _, _, stations = load_all()

    filtered = stations[
        (stations["ph"] >= ph_min) &
        (stations["ph"] <= ph_max)
    ].copy()

    clusters = compute_clusters(filtered)

    features = []
    for c in clusters:
        features.append({
            "type": "Feature",
            "geometry": json.loads(
                c["geometry"].wkt
            ) if hasattr(c["geometry"], "wkt") else None,
            "properties": {
                "cluster_id":    c["cluster_id"],
                "station_count": c["station_count"],
                "avg_ph":        c["avg_ph"],
                "category":      c["category"],
            }
        })

    return JSONResponse(content={
        "type": "FeatureCollection",
        "features": features,
    })