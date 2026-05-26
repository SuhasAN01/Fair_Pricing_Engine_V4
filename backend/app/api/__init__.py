from fastapi import APIRouter

from app.api import analytics, auth, jobs, predictions, users, workers

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(predictions.router)
api_router.include_router(jobs.router)
api_router.include_router(workers.router)
api_router.include_router(analytics.router)
