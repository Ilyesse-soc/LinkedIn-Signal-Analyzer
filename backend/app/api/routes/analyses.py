from __future__ import annotations

from fastapi import APIRouter, Request

from app.schemas.api import AnalyzeResponse, AnalysisListResponse
from app.services.analysis_service import AnalysisService
from app.services.rate_limit import rate_limit

router = APIRouter(tags=["analyses"])


@router.get("/analyses", response_model=AnalysisListResponse)
def list_analyses(request: Request):
    rate_limit(request)
    return AnalysisService().list_analyses()


@router.get("/analyses/{analysis_id}", response_model=AnalyzeResponse)
def get_analysis(request: Request, analysis_id: str):
    rate_limit(request)
    return AnalysisService().get_analysis(analysis_id)
