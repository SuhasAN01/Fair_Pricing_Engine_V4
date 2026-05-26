import json

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.prediction import Prediction
from app.models.user import User
from app.schemas.ml import (
    JobAnalysisRequest,
    JobAnalysisResponse,
    MatchWorkersRequest,
    MatchWorkersResponse,
    NegotiationRequest,
    NegotiationResponse,
    WagePredictionRequest,
    WagePredictionResponse,
)
from app.services.matching_service import matching_service
from app.services.negotiation_service import negotiation_service
from app.services.nlp_analysis_service import nlp_analysis_service
from app.services.wage_model_service import wage_model_service

router = APIRouter(tags=["ML & AI"])


@router.post("/predict-wage", response_model=WagePredictionResponse)
async def predict_wage(
    payload: WagePredictionRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    pred, model_name = wage_model_service.predict(payload.model_dump())
    features = (
        ["experience_years", "skill_tier_enc", "reputation_score",
         "complexity_enc", "urgency_enc", "distance_km", "payment_unit_enc"]
        if wage_model_service._model is not None
        else ["heuristic"]
    )
    record = Prediction(
        user_id=user.id,
        prediction_type="wage",
        input_payload=json.dumps(payload.model_dump()),
        predicted_value=pred,
        metadata_json=json.dumps({"model": model_name}),
    )
    db.add(record)
    db.commit()
    return WagePredictionResponse(
        predicted_wage=pred,
        model=model_name,
        features_used=features,
    )


@router.post("/analyze-job", response_model=JobAnalysisResponse)
async def analyze_job(
    payload: JobAnalysisRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    result = nlp_analysis_service.analyze_job(
        payload.title,
        payload.description,
        payload.payment_unit,
        payload.offered_wage_min,
        payload.offered_wage_max,
        payload.urgency,
    )
    record = Prediction(
        user_id=user.id,
        prediction_type="job_analysis",
        input_payload=json.dumps(payload.model_dump()),
        predicted_value=result["computed_fair_wage"],
        metadata_json=json.dumps(result),
    )
    db.add(record)
    db.commit()
    return JobAnalysisResponse(**result)


@router.post("/match-workers", response_model=MatchWorkersResponse)
async def match_workers(
    payload: MatchWorkersRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    matches = matching_service.match(payload, db=db)
    return MatchWorkersResponse(
        job_title=payload.title or f"Job #{payload.job_id or 'new'}",
        fair_wage=payload.fair_wage,
        matches=matches,
    )


@router.post("/simulate-negotiation", response_model=NegotiationResponse)
async def simulate_negotiation(
    payload: NegotiationRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    result = negotiation_service.simulate(payload)
    record = Prediction(
        user_id=user.id,
        prediction_type="negotiation",
        input_payload=json.dumps(payload.model_dump()),
        predicted_value=result.final_wage,
        metadata_json=result.model_dump_json(),
    )
    db.add(record)
    db.commit()
    return result


@router.get("/history")
async def prediction_history(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
    limit: int = 20,
):
    records = (
        db.query(Prediction)
        .filter(Prediction.user_id == user.id)
        .order_by(Prediction.created_at.desc())
        .limit(limit)
        .all()
    )
    return [
        {
            "id": r.id,
            "type": r.prediction_type,
            "value": r.predicted_value,
            "created_at": r.created_at.isoformat() if r.created_at else None,
        }
        for r in records
    ]
