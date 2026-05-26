# Shramic — Fair Labour Pricing Engine

AI-powered fair wage prediction, NLP job analysis, worker matching, and multi-agent negotiation for India's unorganized gig economy.

## Features

- **ML Wage Prediction** — Random Forest model trained on real transaction data; heuristic fallback when model is absent
- **NLP Job Analysis** — Rule-based NLP extracts complexity, urgency, service type from free-text job postings and computes fair wages
- **Worker Matching** — Skill/reputation/distance scoring matches jobs to optimal workers
- **Negotiation Simulator** — Multi-round agent negotiation converges to fair wage agreement
- **Analytics Dashboard** — Platform-wide metrics, skill distributions, payment unit breakdowns
- **Role-based Auth** — JWT authentication with admin and user roles

---

## Quick Start (Local Development)

### Prerequisites
- Docker Desktop ≥ 24
- Node.js ≥ 18 (for frontend dev server without Docker)
- Python 3.11 (for backend dev server without Docker)

### Option A: Docker Compose (recommended)

```bash
# Clone and start all services
cp .env.example .env   # edit DATABASE_URL, SECRET_KEY as needed
docker compose up --build

# Services start at:
#  API:      http://localhost:8000
#  Docs:     http://localhost:8000/docs
#  Frontend: http://localhost:3000
```

Database is auto-seeded from legacy CSVs on first startup.

**Default credentials:**
| Email | Password | Role |
|-------|----------|------|
| admin@shramic.com | admin12345 | admin |
| user@shramic.com | user12345 | user |

---

### Option B: Manual Dev Setup

**Backend:**
```bash
cd backend
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Set up .env
cp ../.env.example .env
# Edit DATABASE_URL to point at your local Postgres

# Run migrations & seed
python -m scripts.seed_data --limit 500

# Start API server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Frontend:**
```bash
cd frontend
npm install
# Create .env.local
echo "NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1" > .env.local
npm run dev
```

---

## Running Tests

```bash
cd backend
python -m pytest app/tests/ -v
```

Tests use an in-memory SQLite database. No external services required.

---

## API Reference

Full interactive documentation at `http://localhost:8000/docs`

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | Health check |
| `/api/v1/auth/register` | POST | Create account |
| `/api/v1/auth/login` | POST | Get JWT token |
| `/api/v1/users/me` | GET | Current user |
| `/api/v1/users/me` | PATCH | Update profile |
| `/api/v1/predict-wage` | POST | ML wage prediction |
| `/api/v1/analyze-job` | POST | NLP job analysis |
| `/api/v1/match-workers` | POST | Worker matching |
| `/api/v1/simulate-negotiation` | POST | Negotiation sim |
| `/api/v1/history` | GET | Prediction history |
| `/api/v1/jobs` | GET | Jobs list |
| `/api/v1/workers` | GET | Workers list |
| `/api/v1/analytics/summary` | GET | Platform analytics |
| `/api/v1/analytics/admin-stats` | GET | Admin-only stats |

---

## Deployment

### Render (Backend + Frontend + PostgreSQL)

```bash
# In project root
render blueprint apply render.yaml
```

Set these env vars in Render dashboard:
- `DATABASE_URL` — auto-injected from managed PostgreSQL
- `SECRET_KEY` — auto-generated (or set your own)
- `CORS_ORIGINS` — set to your Vercel frontend URL

### Railway (Backend)

```bash
cd backend
railway up
```

### Vercel (Frontend)

```bash
cd frontend
vercel deploy --prod
```

Set `NEXT_PUBLIC_API_URL` to your Railway/Render backend URL.

### Neon PostgreSQL

1. Create a Neon project at https://neon.tech
2. Copy connection string: `postgresql://user:pass@ep-xxx.us-east-1.aws.neon.tech/pricing_engine?sslmode=require`
3. Set as `DATABASE_URL` in your backend environment

---

## Project Structure

```
Pricing_engine_V4/
├── backend/
│   ├── app/
│   │   ├── api/          # FastAPI routes
│   │   ├── core/         # Config, database, security
│   │   ├── ml/           # NLP phase5_urban module
│   │   ├── models/       # SQLAlchemy models
│   │   ├── schemas/      # Pydantic schemas
│   │   ├── services/     # Business logic (ML, NLP, matching)
│   │   └── tests/        # pytest integration tests
│   ├── models/           # ML model files (wage_model_rf.pkl)
│   ├── scripts/          # Database seeding
│   ├── alembic/          # Migrations
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── app/          # Next.js App Router pages
│   │   │   ├── (dashboard)/  # Protected dashboard routes
│   │   │   ├── login/
│   │   │   └── register/
│   │   ├── components/   # UI & layout components
│   │   ├── context/      # Auth + Theme contexts
│   │   └── lib/          # API client, utilities
│   └── Dockerfile
├── docker-compose.yml    # Full stack local dev
├── render.yaml           # Render cloud deployment
└── .env.example          # Environment config template
```

---

## Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `DATABASE_URL` | ✅ | PostgreSQL connection string |
| `SECRET_KEY` | ✅ | JWT signing key (min 32 chars) |
| `CORS_ORIGINS` | ✅ | Comma-separated frontend URLs |
| `MODEL_PATH` | ❌ | Explicit path to `.pkl` model (auto-detected if empty) |
| `URBAN_MIN_WAGE` | ❌ | Karnataka minimum wage floor (default: 250.0) |
| `DEBUG` | ❌ | Enable debug mode (default: false) |
| `NEXT_PUBLIC_API_URL` | ✅ | Backend API URL for frontend |

---

## Technology Stack

| Layer | Technology |
|-------|-----------|
| Frontend | Next.js 14, TypeScript, Tailwind CSS, Recharts, Framer Motion |
| Backend | FastAPI, SQLAlchemy 2.0, Alembic |
| Database | PostgreSQL 16 |
| ML | scikit-learn (Random Forest), custom NLP rule engine |
| Auth | JWT (python-jose) + bcrypt |
| Deploy | Docker, Render, Railway, Vercel, Neon |
