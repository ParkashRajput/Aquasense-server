from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import stations, districts, stats, export

app = FastAPI(
    title="AquaSense Haryana API",
    description="Water Quality Intelligence — Haryana State · 17 Parameters · 879 Stations",
    version="2.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(stations.router,  prefix="/api")
app.include_router(districts.router, prefix="/api")
app.include_router(stats.router,     prefix="/api")
app.include_router(export.router,    prefix="/api")


@app.get("/")
def root():
    return {
        "status":   "AquaSense Haryana API v2 running",
        "stations": 879,
        "districts": 22,
        "metrics":  17,
    }