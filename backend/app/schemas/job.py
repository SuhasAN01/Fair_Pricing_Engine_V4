from datetime import datetime
from typing import Optional
from pydantic import BaseModel


class JobOut(BaseModel):
    id: int
    title: str
    description: Optional[str] = None
    payment_unit: str
    offered_wage_min: float
    offered_wage_max: float
    urgency: Optional[str] = None
    computed_fair_wage: Optional[float] = None
    inferred_skill_tier: Optional[str] = None
    wage_explanation: Optional[str] = None
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}
