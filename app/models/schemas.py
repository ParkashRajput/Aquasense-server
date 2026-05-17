from pydantic import BaseModel
from typing import Optional, Dict, Any

class MetricStandard(BaseModel):
    min:      Optional[float]
    max:      Optional[float]
    unit:     str
    label:    str
    standard: str

class StatsResponse(BaseModel):
    total:         int
    districts:     int
    safe_count:    int
    warning_count: int
    danger_count:  int
    safe_pct:      float
    avg_ph:        float
    avg_fluoride:  float
    avg_no3:       float
    avg_arsenic:   float
    avg_uranium:   float
    max_fluoride:  float
    max_arsenic:   float
    max_uranium:   float
    max_no3:       float

class MetricStatsResponse(BaseModel):
    metric:       str
    label:        str
    unit:         str
    total:        int
    safe_count:   int
    warning_count:int
    danger_count: int
    safe_pct:     float
    avg:          float
    min_val:      float
    max_val:      float
    std:          float
    limit:        Optional[float]
    standard:     str