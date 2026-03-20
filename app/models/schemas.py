from pydantic import BaseModel
from typing import Optional

class StationProperties(BaseModel):
    id:        int
    location:  str
    ph:        float
    category:  str
    lat:       float
    lon:       float

class StatsResponse(BaseModel):
    total:           int
    avg_ph:          float
    safe_count:      int
    acidic_count:    int
    alkaline_count:  int
    risk_count:      int
    compliance_pct:  float
    ph_min:          float
    ph_max:          float