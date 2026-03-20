import numpy as np
import geopandas as gpd
from sklearn.cluster import DBSCAN
import alphashape

def compute_clusters(stations: gpd.GeoDataFrame) -> list[dict]:
    if stations.empty or len(stations) < 3:
        return []

    coords = stations[["lat", "lon"]].values
    labels = DBSCAN(eps=0.02, min_samples=3).fit(coords).labels_
    stations = stations.copy()
    stations["cluster"] = labels

    results = []
    for cluster_id in set(labels):
        if cluster_id == -1:
            continue

        cluster_pts = stations[stations["cluster"] == cluster_id]
        coords_list = [(row["lon"], row["lat"]) for _, row in cluster_pts.iterrows()]

        if len(coords_list) < 3:
            continue

        shape    = alphashape.alphashape(coords_list, 0.5)
        avg_ph   = float(cluster_pts["ph"].mean())
        category = "Acidic" if avg_ph < 6.5 else "Safe" if avg_ph <= 8.5 else "Alkaline"

        results.append({
            "cluster_id":    int(cluster_id),
            "station_count": len(cluster_pts),
            "avg_ph":        round(avg_ph, 2),
            "category":      category,
            "geometry":      shape,
        })

    return results