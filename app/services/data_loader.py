from pathlib import Path
from functools import lru_cache
import geopandas as gpd
from dotenv import load_dotenv
import os

load_dotenv()

DATA_DIR = Path(os.getenv("DATA_DIR", "./data"))

@lru_cache(maxsize=1)
def load_all():
    boundary = gpd.read_file(DATA_DIR / "hisar_new_boundary.geojson").to_crs("EPSG:4326")
    villages = gpd.read_file(DATA_DIR / "hisar_final_village_boundary.geojson").to_crs("EPSG:4326")
    stations = gpd.read_file(DATA_DIR / "hisar_points_updated.geojson").to_crs("EPSG:4326")

    # normalize column names
    loc_col = next(
        (c for c in stations.columns if c.lower() in ["location","village","name"]),
        None
    )
    ph_col = next(
        (c for c in stations.columns if c.lower() == "ph"),
        None
    )

    stations = stations.rename(columns={loc_col: "location", ph_col: "ph"}).copy()
    stations["ph"]       = stations["ph"].astype(float)
    stations             = stations.dropna(subset=["geometry", "ph"]).reset_index(drop=True)
    stations["id"]       = stations.index + 1
    stations["lat"]      = stations.geometry.y
    stations["lon"]      = stations.geometry.x
    stations["category"] = stations["ph"].apply(classify_ph)

    return boundary, villages, stations


def classify_ph(ph: float) -> str:
    if ph < 6.5:  return "Acidic"
    if ph <= 8.5: return "Safe"
    return "Alkaline"