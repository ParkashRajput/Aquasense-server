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

from scipy.spatial import cKDTree
import numpy as np

def assign_stations_to_villages(villages, stations):
    """
    Assigns each village the pH of its nearest station
    using a KD-Tree — works even when spatial join fails.
    """
    if stations.empty or villages.empty:
        return villages

    # get village centroids
    vill = villages.copy().to_crs("EPSG:4326")
    pts  = stations.copy().to_crs("EPSG:4326")

    vill_coords = np.array([[g.centroid.x, g.centroid.y] for g in vill.geometry])
    stat_coords = np.array([[g.x, g.y] for g in pts.geometry])
    stat_ph     = pts["ph"].values

    # build KD-Tree on station coords
    tree = cKDTree(stat_coords)

    # find nearest station for each village (max 0.15 degrees ~15km)
    dists, idxs = tree.query(vill_coords, k=1, distance_upper_bound=0.15)

    avg_phs     = []
    stat_counts = []

    for dist, idx in zip(dists, idxs):
        if dist == float("inf"):
            avg_phs.append(-1)
            stat_counts.append(0)
        else:
            avg_phs.append(round(float(stat_ph[idx]), 2))
            stat_counts.append(1)

    vill["avg_ph"]        = avg_phs
    vill["station_count"] = stat_counts
    vill["category"]      = vill["avg_ph"].apply(
        lambda x: "None" if x < 0
        else "Acidic"     if x < 6.5
        else "Safe"       if x <= 8.5
        else "Alkaline"
    )

    return vill