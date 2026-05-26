from typing import Optional
from pydantic import BaseModel


class AnalyticsSummary(BaseModel):
    total_jobs: int
    total_workers: int
    total_transactions: int
    total_negotiations: int
    avg_fair_wage: Optional[float] = None
    avg_predicted_wage: Optional[float] = None
    underpaying_jobs_pct: float
    skill_distribution: dict[str, int]
    payment_unit_distribution: dict[str, int]
