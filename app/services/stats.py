import geopandas as gpd

def compute_stats(stations: gpd.GeoDataFrame) -> dict:
    if stations.empty:
        return {
            "total": 0, "avg_ph": 0, "safe_count": 0,
            "acidic_count": 0, "alkaline_count": 0,
            "risk_count": 0, "compliance_pct": 0,
            "ph_min": 0, "ph_max": 0,
        }

    total     = len(stations)
    safe      = int((stations["category"] == "Safe").sum())
    acidic    = int((stations["category"] == "Acidic").sum())
    alkaline  = int((stations["category"] == "Alkaline").sum())
    risk      = acidic + alkaline

    return {
        "total":          total,
        "avg_ph":         round(float(stations["ph"].mean()), 2),
        "safe_count":     safe,
        "acidic_count":   acidic,
        "alkaline_count": alkaline,
        "risk_count":     risk,
        "compliance_pct": round((safe / total) * 100, 1),
        "ph_min":         round(float(stations["ph"].min()), 2),
        "ph_max":         round(float(stations["ph"].max()), 2),
    }