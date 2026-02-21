from __future__ import annotations

import datetime as dt

from fastapi import HTTPException
from sqlalchemy import select

from app.core.db import get_db_session
from app.models.analysis import Analysis, ExtractedProfile, Recommendation, Rewrite, Score
from app.schemas.api import AnalyzeRequest
from app.services.cache import cache_get, cache_set, compute_profile_hash
from app.services.extraction import extract_from_json, extract_from_text
from app.services.keywords import extract_keywords
from app.services.recommendations import build_recommendations
from app.services.rewrites import generate_rewrites
from app.services.scoring import (
    score_clarity,
    score_consistency,
    score_credibility,
    score_searchability,
)


class AnalysisService:
    def analyze(self, payload: AnalyzeRequest) -> dict:
        if payload.input_type == "text":
            if not payload.profile_text:
                raise HTTPException(status_code=422, detail="profile_text is required for input_type=text")
            extracted = extract_from_text(payload.profile_text)
            hash_payload = {"text": extracted}
        else:
            if not payload.profile_json:
                raise HTTPException(status_code=422, detail="profile_json is required for input_type=json")
            extracted = extract_from_json(payload.profile_json)
            hash_payload = {"json": extracted}

        profile_hash = compute_profile_hash(payload.target_role, payload.input_type, hash_payload)
        cache_key = f"cache:{profile_hash}"

        cached = cache_get(cache_key)
        if cached:
            computed = cached
        else:
            keywords = extract_keywords(extracted, payload.target_role)

            clarity, clarity_bd = score_clarity(extracted)
            consistency, consistency_bd = score_consistency(extracted, payload.target_role)
            searchability, searchability_bd = score_searchability(extracted, payload.target_role, keywords)
            credibility, credibility_bd = score_credibility(extracted)

            scores = {
                "clarity": {"score": clarity, "breakdown": clarity_bd},
                "consistency": {"score": consistency, "breakdown": consistency_bd},
                "searchability": {"score": searchability, "breakdown": searchability_bd},
                "credibility": {"score": credibility, "breakdown": credibility_bd},
            }

            recs = build_recommendations(extracted, payload.target_role, keywords, scores)
            rewrites = generate_rewrites(extracted, payload.target_role, keywords)

            computed = {
                "target_role": payload.target_role,
                "extracted": extracted,
                "keywords": keywords,
                "scores": scores,
                "recommendations": recs,
                "rewrites": rewrites,
            }
            cache_set(cache_key, computed)

        # Persist every request
        with get_db_session() as db:
            analysis = Analysis(
                target_role=payload.target_role,
                input_type=payload.input_type,
                profile_hash=profile_hash,
                created_at=dt.datetime.utcnow(),
                label=payload.label,
            )
            db.add(analysis)
            db.flush()  # get id

            ex = computed["extracted"]
            extracted_row = ExtractedProfile(
                analysis_id=analysis.id,
                headline=ex.get("headline") or "",
                about=ex.get("about") or "",
                experiences=ex.get("experiences") or [],
                projects=ex.get("projects") or [],
                skills=ex.get("skills") or [],
            )
            db.add(extracted_row)

            sc = computed["scores"]
            scores_row = Score(
                analysis_id=analysis.id,
                clarity_score=int(sc["clarity"]["score"]),
                consistency_score=int(sc["consistency"]["score"]),
                searchability_score=int(sc["searchability"]["score"]),
                credibility_score=int(sc["credibility"]["score"]),
                breakdown={
                    "clarity": sc["clarity"]["breakdown"],
                    "consistency": sc["consistency"]["breakdown"],
                    "searchability": sc["searchability"]["breakdown"],
                    "credibility": sc["credibility"]["breakdown"],
                },
            )
            db.add(scores_row)

            for r in computed.get("recommendations", []):
                db.add(
                    Recommendation(
                        analysis_id=analysis.id,
                        title=r["title"],
                        reason=r["reason"],
                        fix=r["fix"],
                        example=r["example"],
                    )
                )

            rw = computed.get("rewrites", {})
            db.add(
                Rewrite(
                    analysis_id=analysis.id,
                    headline_variants=rw.get("headline_variants") or [],
                    about_variant=rw.get("about_variant") or "",
                    experience_bullets=rw.get("experience_bullets") or [],
                )
            )

            db.commit()

        response = {"id": analysis.id, **computed}
        return response

    def list_analyses(self) -> dict:
        with get_db_session() as db:
            rows = db.execute(select(Analysis).order_by(Analysis.created_at.desc()).limit(50)).scalars().all()
            items = [
                {
                    "id": a.id,
                    "target_role": a.target_role,
                    "created_at": a.created_at.isoformat(),
                    "label": a.label,
                }
                for a in rows
            ]
            return {"items": items}

    def get_analysis(self, analysis_id: str) -> dict:
        with get_db_session() as db:
            analysis = db.get(Analysis, analysis_id)
            if not analysis:
                raise HTTPException(status_code=404, detail="Not found")

            extracted = analysis.extracted_profile
            scores = analysis.scores
            rewrites = analysis.rewrites

            if not extracted or not scores or not rewrites:
                raise HTTPException(status_code=500, detail="Analysis record incomplete")

            extracted_dict = {
                "headline": extracted.headline,
                "about": extracted.about,
                "experiences": extracted.experiences,
                "projects": extracted.projects,
                "skills": extracted.skills,
            }

            keywords = extract_keywords(extracted_dict, analysis.target_role)

            # rebuild response shape
            out = {
                "id": analysis.id,
                "target_role": analysis.target_role,
                "extracted": extracted_dict,
                "keywords": keywords,
                "scores": {
                    "clarity": {"score": scores.clarity_score, "breakdown": scores.breakdown.get("clarity", {})},
                    "consistency": {
                        "score": scores.consistency_score,
                        "breakdown": scores.breakdown.get("consistency", {}),
                    },
                    "searchability": {
                        "score": scores.searchability_score,
                        "breakdown": scores.breakdown.get("searchability", {}),
                    },
                    "credibility": {
                        "score": scores.credibility_score,
                        "breakdown": scores.breakdown.get("credibility", {}),
                    },
                },
                "recommendations": [
                    {"title": r.title, "reason": r.reason, "fix": r.fix, "example": r.example}
                    for r in (analysis.recommendations or [])
                ],
                "rewrites": {
                    "headline_variants": rewrites.headline_variants,
                    "about_variant": rewrites.about_variant,
                    "experience_bullets": rewrites.experience_bullets,
                },
            }

            return out
