from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field


class AnalyzeRequest(BaseModel):
    target_role: str
    input_type: Literal["text", "json"]
    profile_text: str | None = None
    profile_json: dict[str, Any] | None = None
    label: str | None = None


class KeywordBlock(BaseModel):
    role: list[str]
    tech: list[str]
    missing: list[str]


class ScoreDetail(BaseModel):
    score: int = Field(ge=0, le=100)
    breakdown: dict[str, Any]


class ScoresBlock(BaseModel):
    clarity: ScoreDetail
    consistency: ScoreDetail
    searchability: ScoreDetail
    credibility: ScoreDetail


class RecommendationOut(BaseModel):
    title: str
    reason: str
    fix: str
    example: str


class RewriteOut(BaseModel):
    headline_variants: list[str]
    about_variant: str
    experience_bullets: list[str]


class ExtractedOut(BaseModel):
    headline: str
    about: str
    experiences: list[dict[str, Any]]
    projects: list[dict[str, Any]]
    skills: list[str]


class AnalyzeResponse(BaseModel):
    id: str
    target_role: str
    extracted: ExtractedOut
    keywords: KeywordBlock
    scores: ScoresBlock
    recommendations: list[RecommendationOut]
    rewrites: RewriteOut


class AnalysisListItem(BaseModel):
    id: str
    target_role: str
    created_at: str
    label: str | None


class AnalysisListResponse(BaseModel):
    items: list[AnalysisListItem]
