# Deployment Guide

## Frontend — Vercel

1. Import the `frontend/` directory as a new Vercel project.
2. Set environment variable:
   - `NEXT_PUBLIC_API_URL` = `https://your-api.onrender.com/api/v1`
3. Deploy. Framework preset: **Next.js**.

## Backend — Render / Railway

### Render
- Use `docker/render.yaml` or connect repo with root `backend/Dockerfile`.
- Set `DATABASE_URL` to Neon PostgreSQL connection string.
- Set `SECRET_KEY` (32+ char random string).
- Set `CORS_ORIGINS` to your Vercel URL.

### Railway
```bash
cd backend
railway up
```
Add PostgreSQL plugin and link `DATABASE_URL`.

## Database — Neon PostgreSQL

1. Create project at [neon.tech](https://neon.tech).
2. Copy connection string → `DATABASE_URL`.
3. Run migrations:
```bash
cd backend
alembic upgrade head
python -m scripts.seed_data --limit 200
```

## Local Docker

```bash
cp .env.example .env
docker compose up --build
```

- API: http://localhost:8000/docs
- Frontend: http://localhost:3000
- Postgres: localhost:5432

## Default accounts (after seed)

| Email | Password | Role |
|-------|----------|------|
| admin@shramic.com | admin12345 | admin |
| user@shramic.com | user12345 | user |
