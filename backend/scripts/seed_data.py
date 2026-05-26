"""
Seed PostgreSQL from legacy CSV datasets.
Usage: python -m scripts.seed_data [--limit 500]
"""
import argparse
import logging
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.core.database import SessionLocal, engine, Base
from app.core.security import get_password_hash
from app.models.employer import Employer
from app.models.job import Job
from app.models.transaction import Transaction
from app.models.user import User, UserRole
from app.models.worker import Worker
from app.services.nlp_analysis_service import nlp_analysis_service

logging.basicConfig(level=logging.INFO, format="%(levelname)s | %(message)s")
logger = logging.getLogger("seed")

# Path to legacy CSVs
DATA = Path(__file__).resolve().parents[2] / "Pricing_engine_V4" / "Pricing_engine_V4" / "data" / "processed data"


def _safe_float(val, default: float = 0.0) -> float:
    try:
        v = float(val)
        return v if v == v else default  # NaN check
    except (TypeError, ValueError):
        return default


def _safe_int(val, default: int = 0) -> int:
    try:
        return int(float(val))
    except (TypeError, ValueError):
        return default


def _safe_str(val, default: str = "") -> str:
    if pd.isna(val):
        return default
    return str(val).strip()


def seed(limit: int = 500):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        # ── Users ─────────────────────────────────────────────────────────────
        if not db.query(User).filter(User.email == "admin@shramic.com").first():
            db.add(User(
                email="admin@shramic.com",
                hashed_password=get_password_hash("admin12345"),
                full_name="System Admin",
                role=UserRole.admin,
            ))
            db.add(User(
                email="user@shramic.com",
                hashed_password=get_password_hash("user12345"),
                full_name="Demo User",
                role=UserRole.user,
            ))
            db.commit()
            logger.info("Created demo users: admin@shramic.com / admin12345")

        # ── Employers ─────────────────────────────────────────────────────────
        employer_id_map: dict[int, int] = {}  # legacy_id -> db_id
        employers_csv = DATA / "employers.csv"
        if db.query(Employer).count() == 0 and employers_csv.exists():
            edf = pd.read_csv(employers_csv).head(limit)
            for _, row in edf.iterrows():
                legacy_id = _safe_int(row.get("id"), 0)
                emp = Employer(
                    name=_safe_str(row.get("name"), "Unknown Employer"),
                    district=_safe_str(row.get("district_id")),
                    is_active=True,
                )
                db.add(emp)
                db.flush()  # get new ID without committing
                employer_id_map[legacy_id] = emp.id
            db.commit()
            logger.info("Seeded %d employers", len(employer_id_map))
        else:
            # Build map from existing records
            for emp in db.query(Employer).all():
                employer_id_map[emp.id] = emp.id

        # ── Workers ───────────────────────────────────────────────────────────
        worker_id_map: dict[int, int] = {}  # legacy_id -> db_id
        workers_csv = DATA / "workers_final.csv"
        if db.query(Worker).count() == 0 and workers_csv.exists():
            wdf = pd.read_csv(workers_csv).head(limit)
            for _, row in wdf.iterrows():
                legacy_id = _safe_int(row.get("id"), 0)
                skill = _safe_str(row.get("skill_tier"), "Semi-Skilled")
                if skill not in ["Entry", "Semi-Skilled", "Skilled", "Highly Skilled"]:
                    skill = "Semi-Skilled"
                w = Worker(
                    name=_safe_str(row.get("name"), "Worker"),
                    age=_safe_int(row.get("age")) if pd.notna(row.get("age", None)) else None,
                    district=_safe_str(row.get("district_id")),
                    experience_years=_safe_float(row.get("experience_years"), 0.0),
                    skill_tier=skill,
                    reputation_score=min(5.0, max(0.0, _safe_float(row.get("reputation_score"), 3.0))),
                    is_active=bool(row.get("is_active", True)),
                )
                db.add(w)
                db.flush()
                worker_id_map[legacy_id] = w.id
            db.commit()
            logger.info("Seeded %d workers", len(worker_id_map))
        else:
            for w in db.query(Worker).all():
                worker_id_map[w.id] = w.id

        # ── Jobs ─────────────────────────────────────────────────────────────
        job_id_map: dict[int, int] = {}  # legacy_id -> db_id
        jobs_csv = DATA / "jobs_final.csv"
        if db.query(Job).count() == 0 and jobs_csv.exists():
            jdf = pd.read_csv(jobs_csv).head(min(limit, 200))
            for _, row in jdf.iterrows():
                legacy_id = _safe_int(row.get("id"), 0)
                title = _safe_str(row.get("title"), "Job")
                desc = _safe_str(row.get("description"), "")
                payment_unit = _safe_str(row.get("payment_unit"), "per hour")
                wage_min = _safe_float(row.get("offered_wage_min"), 500.0)
                wage_max = _safe_float(row.get("offered_wage_max"), 500.0)
                urgency = _safe_str(row.get("urgency"), "This Week")

                # Map employer FK safely
                leg_emp_id = _safe_int(row.get("employer_id"), 0)
                db_emp_id = employer_id_map.get(leg_emp_id)

                # NLP analysis
                try:
                    analysis = nlp_analysis_service.analyze_job(
                        title, desc, payment_unit, wage_min, wage_max, urgency
                    )
                    fair_wage = analysis["computed_fair_wage"]
                    skill_tier = analysis["inferred_skill_tier"]
                    explanation = analysis["wage_explanation"]
                except Exception:
                    fair_wage = wage_min
                    skill_tier = "Semi-Skilled"
                    explanation = ""

                j = Job(
                    employer_id=db_emp_id,
                    job_role_id=_safe_int(row.get("job_role_id")),
                    title=title,
                    description=desc if desc else None,
                    payment_unit=payment_unit,
                    offered_wage_min=wage_min,
                    offered_wage_max=wage_max,
                    urgency=urgency,
                    computed_fair_wage=fair_wage,
                    inferred_skill_tier=skill_tier,
                    wage_explanation=explanation,
                    is_active=bool(row.get("is_active", True)),
                )
                db.add(j)
                db.flush()
                job_id_map[legacy_id] = j.id
            db.commit()
            logger.info("Seeded %d jobs", len(job_id_map))
        else:
            for j in db.query(Job).all():
                job_id_map[j.id] = j.id

        # ── Transactions ─────────────────────────────────────────────────────
        transactions_csv = DATA / "transactions.csv"
        if db.query(Transaction).count() == 0 and transactions_csv.exists():
            tdf = pd.read_csv(transactions_csv, on_bad_lines="skip").head(min(limit, 1000))
            count = 0
            for _, row in tdf.iterrows():
                leg_worker_id = _safe_int(row.get("worker_id"), 0)
                leg_job_id = _safe_int(row.get("job_role_id"), 0)

                # Resolve worker FK — create placeholder if missing
                db_worker_id = worker_id_map.get(leg_worker_id)
                if db_worker_id is None:
                    continue  # skip orphan transactions

                t = Transaction(
                    worker_id=db_worker_id,
                    job_id=job_id_map.get(leg_job_id),
                    wage_paid=_safe_float(row.get("wage_paid"), 0.0),
                    payment_unit=_safe_str(row.get("payment_unit"), "per hour"),
                    complexity=_safe_str(row.get("complexity")),
                    urgency_level=_safe_str(row.get("urgency_level")),
                    distance_km=_safe_float(row.get("distance_km")),
                )
                db.add(t)
                count += 1
                if count % 100 == 0:
                    db.commit()
            db.commit()
            logger.info("Seeded %d transactions", count)

    except Exception as exc:
        db.rollback()
        logger.error("Seed failed: %s", exc, exc_info=True)
        raise
    finally:
        db.close()

    logger.info("Seed complete.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Seed PostgreSQL from legacy CSVs")
    parser.add_argument("--limit", type=int, default=500)
    args = parser.parse_args()
    seed(args.limit)
