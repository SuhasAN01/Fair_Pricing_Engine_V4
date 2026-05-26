from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.api.deps import get_admin_user, get_current_user
from app.core.database import get_db
from app.models.job import Job
from app.models.negotiation import Negotiation
from app.models.prediction import Prediction
from app.models.transaction import Transaction
from app.models.user import User
from app.models.worker import Worker
from app.schemas.analytics import AnalyticsSummary

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/summary", response_model=AnalyticsSummary)
def analytics_summary(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    total_jobs = db.query(func.count(Job.id)).scalar() or 0
    total_workers = db.query(func.count(Worker.id)).scalar() or 0
    total_transactions = db.query(func.count(Transaction.id)).scalar() or 0
    total_negotiations = db.query(func.count(Negotiation.id)).scalar() or 0
    avg_fair = db.query(func.avg(Job.computed_fair_wage)).filter(Job.computed_fair_wage.isnot(None)).scalar()
    avg_pred = db.query(func.avg(Prediction.predicted_value)).scalar()

    skill_rows = db.query(Worker.skill_tier, func.count(Worker.id)).group_by(Worker.skill_tier).all()
    payment_rows = db.query(Job.payment_unit, func.count(Job.id)).group_by(Job.payment_unit).limit(10).all()

    jobs_with_fair = db.query(Job).filter(Job.computed_fair_wage.isnot(None)).count()
    underpaying = 0
    if jobs_with_fair:
        for j in db.query(Job).filter(Job.computed_fair_wage.isnot(None)).limit(500).all():
            if j.computed_fair_wage and j.offered_wage_max and j.computed_fair_wage > j.offered_wage_max * 1.05:
                underpaying += 1
        underpay_pct = (underpaying / min(jobs_with_fair, 500)) * 100 if jobs_with_fair else 0
    else:
        underpay_pct = 0.0

    return AnalyticsSummary(
        total_jobs=total_jobs,
        total_workers=total_workers,
        total_transactions=total_transactions,
        total_negotiations=total_negotiations,
        avg_fair_wage=round(float(avg_fair), 2) if avg_fair else None,
        avg_predicted_wage=round(float(avg_pred), 2) if avg_pred else None,
        underpaying_jobs_pct=round(underpay_pct, 1),
        skill_distribution={r[0]: r[1] for r in skill_rows},
        payment_unit_distribution={r[0]: r[1] for r in payment_rows},
    )


@router.get("/admin-stats", response_model=AnalyticsSummary)
def admin_stats(
    db: Session = Depends(get_db),
    admin: User = Depends(get_admin_user),
):
    return analytics_summary(db=db, user=admin)
