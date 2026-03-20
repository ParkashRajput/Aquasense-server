from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import stations, clusters, stats, export

app = FastAPI(
    title="AquaSense API",
    description="Water Quality Intelligence — Hisar District",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Vite dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(stations.router, prefix="/api")
app.include_router(clusters.router, prefix="/api")
app.include_router(stats.router,    prefix="/api")
app.include_router(export.router,   prefix="/api")

@app.get("/")
def root():
    return {"status": "AquaSense API is running"}