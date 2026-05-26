from pydantic import BaseModel, Field


class WagePredictionRequest(BaseModel):
    experience_years: float = Field(ge=0, le=50)
    skill_tier: str = Field(description="Entry | Semi-Skilled | Skilled | Highly Skilled")
    reputation_score: float = Field(ge=0, le=5)
    complexity: str = Field(description="simple | medium | complex")
    urgency_level: str = Field(description="low | medium | high")
    distance_km: float = Field(ge=0, le=500)
    payment_unit: str = Field(description="e.g. per hour, per km")


class WagePredictionResponse(BaseModel):
    predicted_wage: float
    model: str
    features_used: list[str]


class JobAnalysisRequest(BaseModel):
    title: str = Field(min_length=2, max_length=255)
    description: str = Field(min_length=10)
    payment_unit: str = "per hour"
    offered_wage_min: float = Field(ge=0)
    offered_wage_max: float = Field(ge=0)
    urgency: str = "REG"


class JobAnalysisResponse(BaseModel):
    computed_fair_wage: float
    total_multiplier: float
    inferred_skill_tier: str
    wage_explanation: str
    offered_vs_fair: str
    was_clamped: bool
    extracted_params: dict
    market_signal_detected: bool
    welfare_fund_rate: float = 0.0


class MatchWorkersRequest(BaseModel):
    job_id: int | None = None
    title: str | None = None
    fair_wage: float = Field(gt=0)
    skill_required: int = Field(ge=1, le=4, default=2)
    num_workers: int = Field(default=20, ge=5, le=100)


class WorkerMatch(BaseModel):
    worker_id: str
    skill_tier: int
    experience_years: float
    rating: float
    distance_km: float
    expected_wage: float
    score: float


class MatchWorkersResponse(BaseModel):
    job_title: str
    fair_wage: float
    matches: list[WorkerMatch]


class NegotiationRequest(BaseModel):
    worker_expected_wage: float = Field(gt=0)
    employer_offer: float = Field(gt=0)
    worker_id: str | None = None
    max_rounds: int = Field(default=5, ge=1, le=20)


class NegotiationRound(BaseModel):
    round: int
    worker_ask: float
    employer_offer: float


class NegotiationResponse(BaseModel):
    final_wage: float
    rounds: list[NegotiationRound]
    status: str
