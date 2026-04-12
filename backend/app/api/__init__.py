from fastapi import APIRouter

from app.api.jobs import router as jobs_router
from app.api.stems import router as stems_router

router = APIRouter(prefix="/api")
router.include_router(jobs_router)
router.include_router(stems_router)
