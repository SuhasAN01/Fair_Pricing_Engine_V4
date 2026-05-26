from datetime import datetime
from typing import Optional
from pydantic import BaseModel


class WorkerOut(BaseModel):
    id: int
    name: str
    age: Optional[int] = None
    district: Optional[str] = None
    experience_years: float
    skill_tier: str
    reputation_score: float
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}
