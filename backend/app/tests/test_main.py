"""
Integration tests for Shramic Pricing Engine API.
Run: cd backend && python -m pytest app/tests/ -v
"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, StaticPool
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.core.database import Base, get_db
from app.core.security import get_password_hash
from app.models.user import User, UserRole

# In-memory SQLite for tests
TEST_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    db.add(User(
        email="test@shramic.com",
        hashed_password=get_password_hash("testpass1"),
        full_name="Test User",
        role=UserRole.user,
    ))
    db.add(User(
        email="admin@shramic.com",
        hashed_password=get_password_hash("adminpass1"),
        full_name="Admin User",
        role=UserRole.admin,
    ))
    db.commit()
    db.close()
    yield
    Base.metadata.drop_all(bind=engine)


def get_token(email: str = "test@shramic.com", password: str = "testpass1") -> str:
    resp = client.post(
        "/api/v1/auth/login",
        data={"username": email, "password": password},
    )
    assert resp.status_code == 200, resp.text
    return resp.json()["access_token"]


# ── Health ────────────────────────────────────────────────────────────────────

def test_health():
    resp = client.get("/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "ok"
    assert "version" in data


# ── Auth ──────────────────────────────────────────────────────────────────────

def test_register():
    resp = client.post("/api/v1/auth/register", json={
        "email": "new@shramic.com",
        "password": "newpass123",
        "full_name": "New User",
        "role": "user",
    })
    assert resp.status_code == 201
    data = resp.json()
    assert data["email"] == "new@shramic.com"


def test_register_duplicate_email():
    resp = client.post("/api/v1/auth/register", json={
        "email": "test@shramic.com",
        "password": "testpass1",
        "full_name": "Dup User",
        "role": "user",
    })
    assert resp.status_code == 400


def test_login_success():
    token = get_token()
    assert len(token) > 10


def test_login_wrong_password():
    resp = client.post("/api/v1/auth/login", data={"username": "test@shramic.com", "password": "wrong"})
    assert resp.status_code == 401


def test_get_me():
    token = get_token()
    resp = client.get("/api/v1/users/me", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200
    assert resp.json()["email"] == "test@shramic.com"


# ── Wage Prediction ───────────────────────────────────────────────────────────

def test_predict_wage():
    token = get_token()
    resp = client.post("/api/v1/predict-wage", json={
        "experience_years": 5,
        "skill_tier": "Skilled",
        "reputation_score": 4.2,
        "complexity": "medium",
        "urgency_level": "medium",
        "distance_km": 10,
        "payment_unit": "per hour",
    }, headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200
    data = resp.json()
    assert data["predicted_wage"] > 0
    assert data["model"] in ["random_forest", "heuristic_fallback"]


# ── Job Analysis ──────────────────────────────────────────────────────────────

def test_analyze_job():
    token = get_token()
    resp = client.post("/api/v1/analyze-job", json={
        "title": "Electrician",
        "description": "Complex wiring fault in commercial premises. Govt licensed technician required. Same-day urgent service.",
        "payment_unit": "per hour",
        "offered_wage_min": 200,
        "offered_wage_max": 400,
        "urgency": "Today",
    }, headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200
    data = resp.json()
    assert data["computed_fair_wage"] > 0
    assert "wage_explanation" in data
    assert data["inferred_skill_tier"] == "Skilled"


# ── Worker Matching ───────────────────────────────────────────────────────────

def test_match_workers():
    token = get_token()
    resp = client.post("/api/v1/match-workers", json={
        "title": "Electrician Repair",
        "fair_wage": 1000,
        "skill_required": 3,
        "num_workers": 20,
    }, headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["matches"]) > 0
    assert data["fair_wage"] == 1000


# ── Negotiation ───────────────────────────────────────────────────────────────

def test_simulate_negotiation():
    token = get_token()
    resp = client.post("/api/v1/simulate-negotiation", json={
        "worker_expected_wage": 1200,
        "employer_offer": 1000,
        "max_rounds": 5,
    }, headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200
    data = resp.json()
    assert data["final_wage"] > 0
    assert len(data["rounds"]) > 0
    assert data["status"] in ["agreed", "compromise"]


# ── Analytics ─────────────────────────────────────────────────────────────────

def test_analytics_summary():
    token = get_token()
    resp = client.get("/api/v1/analytics/summary", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200
    data = resp.json()
    assert "total_jobs" in data
    assert "total_workers" in data


# ── Prediction History ────────────────────────────────────────────────────────

def test_prediction_history_empty():
    token = get_token()
    resp = client.get("/api/v1/history", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)


# ── Jobs List ─────────────────────────────────────────────────────────────────

def test_jobs_list_empty():
    token = get_token()
    resp = client.get("/api/v1/jobs", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)


# ── Workers List ──────────────────────────────────────────────────────────────

def test_workers_list_empty():
    token = get_token()
    resp = client.get("/api/v1/workers", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)


# ── Admin Access Control ──────────────────────────────────────────────────────

def test_admin_stats_forbidden_for_user():
    token = get_token()
    resp = client.get("/api/v1/analytics/admin-stats", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 403


def test_admin_stats_allowed_for_admin():
    token = get_token("admin@shramic.com", "adminpass1")
    resp = client.get("/api/v1/analytics/admin-stats", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200
