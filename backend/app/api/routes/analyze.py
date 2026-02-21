from __future__ import annotations

from fastapi import APIRouter, Depends, Request

from app.schemas.api import AnalyzeRequest, AnalyzeResponse
from app.services.analysis_service import AnalysisService
from app.services.rate_limit import rate_limit

router = APIRouter(tags=["analysis"])


def get_service() -> AnalysisService:
    return AnalysisService()


@router.post("/analyze", response_model=AnalyzeResponse)
def analyze_profile(
    request: Request,
    payload: AnalyzeRequest,
    service: AnalysisService = Depends(get_service),
):
    rate_limit(request)
    return service.analyze(payload)
