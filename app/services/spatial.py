import numpy as np
import geopandas as gpd
from scipy.spatial import cKDTree
from app.services.data_loader import classify_metric, STANDARDS


def compute_district_choropleth(districts: gpd.GeoDataFrame, stations: gpd.GeoDataFrame, metric: str) -> gpd.GeoDataFrame:
    """
    Assigns each district the average value of `metric`
    from stations spatially joined within it.
    Falls back to centroid nearest-station if join yields < 30% match.
    """
    vill = districts.copy().reset_index(drop=True)
    pts  = stations.copy()

    if metric not in pts.columns:
        vill["avg_val"]      = -1
        vill["station_count"]= 0
        vill["category"]     = "None"
        return vill

    pts = pts[pts[metric].notna()].copy()

    try:
        joined = gpd.sjoin(
            pts[[metric, "geometry"]],
            vill[["geometry"]].reset_index().rename(columns={"index": "dist_idx"}),
            how="left",
            predicate="within"
        )
        matched = joined["dist_idx"].notna().sum()

        if matched < len(pts) * 0.3:
            raise ValueError("Too few matches, using KDTree fallback")

        dist_stats = (
            joined.dropna(subset=["dist_idx"])
            .groupby("dist_idx")[metric]
            .agg(avg_val="mean", station_count="count")
            .reset_index()
        )
        dist_stats["dist_idx"] = dist_stats["dist_idx"].astype(int)
        vill["dist_idx"] = vill.index
        vill = vill.merge(dist_stats, on="dist_idx", how="left")

    except Exception:
        # KDTree fallback — nearest station to district centroid
        centroids    = np.array([[g.centroid.x, g.centroid.y] for g in vill.geometry])
        stat_coords  = np.array([[g.x, g.y] for g in pts.geometry])
        stat_vals    = pts[metric].values

        tree = cKDTree(stat_coords)
        dists, idxs = tree.query(centroids, k=min(5, len(pts)))

        avg_vals    = []
        stat_counts = []

        for d_row, i_row in zip(dists, idxs):
            if isinstance(i_row, np.integer):
                i_row = [i_row]
                d_row = [d_row]
            valid = [(d, i) for d, i in zip(d_row, i_row) if d < 0.5 and i < len(stat_vals)]
            if valid:
                avg_vals.append(round(float(np.mean([stat_vals[i] for _, i in valid])), 2))
                stat_counts.append(len(valid))
            else:
                avg_vals.append(-1)
                stat_counts.append(0)

        vill["avg_val"]       = avg_vals
        vill["station_count"] = stat_counts

    vill["avg_val"]       = vill["avg_val"].fillna(-1).round(2)
    vill["station_count"] = vill["station_count"].fillna(0).astype(int)
    vill["category"]      = vill["avg_val"].apply(
        lambda x: "None" if x < 0 else classify_metric(metric, x)
    )

    return vill