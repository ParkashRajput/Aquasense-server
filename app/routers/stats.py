from fastapi import APIRouter, Query
from app.services.data_loader import load_all, ALL_METRICS
from app.services.stats import compute_overview_stats, compute_metric_stats
from typing import Optional

router = APIRouter()


@router.get("/stats")
def get_overview_stats(
    district: Optional[str] = Query(None),
):
    """Overall dashboard stats."""
    _, _, stations = load_all()
    filtered = stations.copy()
    if district:
        filtered = filtered[filtered["district"].str.lower() == district.lower()]
    return compute_overview_stats(filtered)


@router.get("/stats/metric")
def get_metric_stats(
    metric:   str           = Query("ph"),
    district: Optional[str] = Query(None),
):
    """Detailed stats for one metric."""
    _, _, stations = load_all()
    filtered = stations.copy()
    if district:
        filtered = filtered[filtered["district"].str.lower() == district.lower()]
    return compute_metric_stats(filtered, metric)


@router.get("/stats/all-metrics")
def get_all_metric_stats(
    district: Optional[str] = Query(None),
):
    """Stats for every metric in one call — used for the overview panel."""
    _, _, stations = load_all()
    filtered = stations.copy()
    if district:
        filtered = filtered[filtered["district"].str.lower() == district.lower()]
    return {m: compute_metric_stats(filtered, m) for m in ALL_METRICS}