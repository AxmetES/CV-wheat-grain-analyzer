from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class CountsSchema(BaseModel):
    healthy_seed: int
    bad_seed: int
    impurity: int


class AnalysisResultCreate(BaseModel):
    user_id: Optional[str] = None
    username: Optional[str] = None
    total: int
    healthy: int
    bad: int
    impurity: int
    bad_percent: float
    verdict: str
    image_base64: Optional[str] = None


class AnalysisResultResponse(AnalysisResultCreate):
    id: int
    timestamp: datetime

    class Config:
        from_attributes = True


class AnalyzeResponse(BaseModel):
    timestamp: str
    total: int
    counts: CountsSchema
    bad_percent: float
    verdict: str
    image_base64: str
