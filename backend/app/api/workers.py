from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.user import User
from app.models.worker import Worker
from app.schemas.worker import WorkerOut

router = APIRouter(prefix="/workers", tags=["Workers"])


@router.get("", response_model=list[WorkerOut])
def list_workers(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    skill_tier: str | None = None,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    q = db.query(Worker).filter(Worker.is_active == True)
    if skill_tier:
        q = q.filter(Worker.skill_tier == skill_tier)
    return q.order_by(Worker.id).offset(skip).limit(limit).all()
