from fastapi import APIRouter

from app.api.routes import analyses, analyze

router = APIRouter(prefix="/api")
router.include_router(analyze.router)
router.include_router(analyses.router)
