from __future__ import annotations

import math
import re

from app.services.embeddings import get_embedder
from app.services.role_taxonomy import BUZZWORDS, ROLE_KEYWORDS


METRIC_RE = re.compile(r"(\b\d{1,3}%\b|\b\d{1,3}\s?x\b|\b\d+(?:\.\d+)?\s?(?:k|m|bn)\b|\$\s?\d+)", re.IGNORECASE)


def _clamp(score: float) -> int:
    return max(0, min(100, int(round(score))))


def score_clarity(profile: dict) -> tuple[int, dict]:
    headline = (profile.get("headline") or "").strip()
    about = (profile.get("about") or "").strip()

    headline_len = len(headline)
    about_lines = [ln.strip() for ln in about.splitlines() if ln.strip()]

    penalties = []
    score = 90.0

    if headline_len < 20:
        score -= 15
        penalties.append("Headline trop court: manque de précision.")
    if headline_len > 140:
        score -= 10
        penalties.append("Headline trop long: difficile à scanner.")

    if len(about_lines) == 0:
        score -= 20
        penalties.append("About manquant: pas de contexte ni de positionnement.")
    elif len(about_lines) > 10:
        score -= 12
        penalties.append("About trop long: dilue le message.")

    all_text = f"{headline}\n{about}".lower()
    buzz_count = sum(1 for b in BUZZWORDS if b in all_text)
    if buzz_count:
        score -= min(12, buzz_count * 4)
        penalties.append("Trop de buzzwords: peu d’information vérifiable.")

    breakdown = {
        "headline_len": headline_len,
        "about_lines": len(about_lines),
        "buzzwords_detected": buzz_count,
        "penalties": penalties,
    }
    return _clamp(score), breakdown


def score_consistency(profile: dict, target_role: str) -> tuple[int, dict]:
    role_kw = ROLE_KEYWORDS.get(target_role, [target_role.lower()])

    headline = (profile.get("headline") or "").lower()
    about = (profile.get("about") or "").lower()
    exp_titles = " ".join([str(e.get("title") or "").lower() for e in (profile.get("experiences") or [])])

    def hit_ratio(text: str) -> float:
        hits = [k for k in role_kw if k in text]
        return (len(set(hits)) / max(1, len(set(role_kw))))

    keyword_score = (hit_ratio(headline) * 0.4 + hit_ratio(about) * 0.3 + hit_ratio(exp_titles) * 0.3) * 100

    embedder = get_embedder()
    embedding_score = None
    if embedder is not None:
        try:
            vecs = embedder.encode([target_role, profile.get("headline") or "", profile.get("about") or ""])
            target, h, a = vecs[0], vecs[1], vecs[2]

            def cosine(u, v) -> float:
                dot = float((u * v).sum())
                nu = math.sqrt(float((u * u).sum()))
                nv = math.sqrt(float((v * v).sum()))
                if nu == 0 or nv == 0:
                    return 0.0
                return dot / (nu * nv)

            embedding_score = ((cosine(target, h) + cosine(target, a)) / 2.0) * 100
        except Exception:
            embedding_score = None

    score = keyword_score
    signals = ["Cohérence estimée via recouvrement de mots-clés."]
    if embedding_score is not None:
        score = (keyword_score * 0.6) + (embedding_score * 0.4)
        signals.append("Similarité sémantique (embeddings) disponible.")

    breakdown = {
        "method": "keywords+embeddings" if embedding_score is not None else "keywords",
        "keyword_component": round(keyword_score, 1),
        "embedding_component": round(embedding_score, 1) if embedding_score is not None else None,
        "signals": signals,
    }

    return _clamp(score), breakdown


def score_searchability(profile: dict, target_role: str, keywords: dict) -> tuple[int, dict]:
    role_kw = ROLE_KEYWORDS.get(target_role, [target_role.lower()])
    missing = keywords.get("missing", [])

    coverage = 1.0 - (len(missing) / max(1, len(role_kw)))

    tech_hits = len(keywords.get("tech", []))
    tech_bonus = min(10, tech_hits * 1.5)

    score = (coverage * 90) + tech_bonus
    breakdown = {
        "role_keyword_coverage": round(coverage * 100, 1),
        "tech_hits": tech_hits,
        "missing": missing,
        "notes": ["Score basé sur la couverture de mots-clés pour le rôle cible."],
    }
    return _clamp(score), breakdown


def score_credibility(profile: dict) -> tuple[int, dict]:
    bullets = []
    for e in profile.get("experiences", []) or []:
        bullets.extend([str(b) for b in (e.get("bullets") or [])])

    projects = profile.get("projects", []) or []
    project_text = " ".join([f"{p.get('name','')} {p.get('description','')}" for p in projects if isinstance(p, dict)])

    text = (" ".join(bullets) + " " + project_text).lower()
    metric_hits = len(METRIC_RE.findall(text))

    score = 55 + min(35, metric_hits * 8)
    penalties = []
    if metric_hits == 0:
        penalties.append("Aucune métrique / impact chiffré détecté.")
        score -= 15

    breakdown = {
        "metric_signals": metric_hits,
        "penalties": penalties,
        "notes": ["On privilégie la preuve (impact, résultats) plutôt que les affirmations."],
    }

    return _clamp(score), breakdown
