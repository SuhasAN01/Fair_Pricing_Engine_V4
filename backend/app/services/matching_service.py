import random
from typing import Optional

from sqlalchemy.orm import Session

from app.models.worker import Worker
from app.schemas.ml import MatchWorkersRequest, WorkerMatch

SKILL_TIER_MAP = {"Entry": 1, "Semi-Skilled": 2, "Skilled": 3, "Highly Skilled": 4}
SKILL_INT_TO_STR = {1: "Entry", 2: "Semi-Skilled", 3: "Skilled", 4: "Highly Skilled"}


class MatchingService:
    def _score(self, w: dict, fair_wage: float, skill_required: int) -> float:
        skill_match_score = (4 - abs(w["skill_tier"] - skill_required)) * 2
        distance_penalty = w["distance_km"] * 0.5
        wage_penalty = abs(w["expected_wage"] - fair_wage) * 0.01
        rating_bonus = w["rating"] * 0.5
        return skill_match_score + rating_bonus - distance_penalty - wage_penalty

    def _db_workers(
        self,
        db: Session,
        fair_wage: float,
        skill_required: int,
        n: int,
    ) -> list[dict]:
        """Fetch real workers from DB, augment with estimated distance."""
        workers_q = (
            db.query(Worker)
            .filter(Worker.is_active == True)
            .limit(n * 3)
            .all()
        )
        result = []
        for w in workers_q:
            skill_int = SKILL_TIER_MAP.get(w.skill_tier, 2)
            skill_bias = (
                0.85 if skill_int < skill_required
                else 1.15 if skill_int > skill_required
                else 1.0
            )
            expected_wage = round(fair_wage * skill_bias, 2)
            result.append({
                "worker_id": f"W{w.id}",
                "skill_tier": skill_int,
                "experience_years": round(w.experience_years, 1),
                "rating": round(w.reputation_score, 2),
                "distance_km": round(random.uniform(1, 30), 1),
                "expected_wage": expected_wage,
            })
        return result

    def _mock_workers(
        self, job_id: int, fair_wage: float, skill_required: int, n: int
    ) -> list[dict]:
        """Generate synthetic workers when DB is empty or unavailable."""
        workers = []
        for i in range(n):
            skill = max(1, min(4, skill_required + random.choice([-1, 0, 0, 1])))
            experience = round(random.uniform(1, 15), 1)
            rating = round(random.uniform(3.0, 5.0), 2)
            distance = round(random.uniform(1, 30), 1)
            bias = 0.9 if skill < skill_required else 1.1 if skill > skill_required else 1.0
            expected_wage = round(fair_wage * bias * random.uniform(0.95, 1.05), 2)
            workers.append({
                "worker_id": f"{job_id}_{i}",
                "skill_tier": skill,
                "experience_years": experience,
                "rating": rating,
                "distance_km": distance,
                "expected_wage": expected_wage,
            })
        return workers

    def match(
        self,
        req: MatchWorkersRequest,
        db: Optional[Session] = None,
    ) -> list[WorkerMatch]:
        job_id = req.job_id or 0

        if db is not None:
            workers = self._db_workers(db, req.fair_wage, req.skill_required, req.num_workers)
            if not workers:
                workers = self._mock_workers(
                    job_id, req.fair_wage, req.skill_required, req.num_workers
                )
        else:
            workers = self._mock_workers(
                job_id, req.fair_wage, req.skill_required, req.num_workers
            )

        scored = sorted(
            workers,
            key=lambda w: self._score(w, req.fair_wage, req.skill_required),
            reverse=True,
        )

        return [
            WorkerMatch(
                worker_id=str(w["worker_id"]),
                skill_tier=int(w["skill_tier"]),
                experience_years=float(w["experience_years"]),
                rating=float(w["rating"]),
                distance_km=float(w["distance_km"]),
                expected_wage=float(w["expected_wage"]),
                score=round(self._score(w, req.fair_wage, req.skill_required), 2),
            )
            for w in scored[:10]
        ]


matching_service = MatchingService()
