from fastapi import APIRouter, Query
from app.services.data_loader import load_all
from app.services.stats import compute_stats
from app.models.schemas import StatsResponse
from typing import Optional

router = APIRouter()

@router.get("/stats", response_model=StatsResponse)
def get_stats(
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

    return compute_stats(filtered)