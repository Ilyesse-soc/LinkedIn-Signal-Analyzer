from __future__ import annotations

import os

from openai import OpenAI

from app.core.settings import get_settings
from app.services.role_taxonomy import ROLE_KEYWORDS


def _rule_based_rewrites(profile: dict, target_role: str, keywords: dict) -> dict:
    tech = keywords.get("tech", [])
    top_tech = ", ".join(tech[:3]) if tech else "SQL, Python, Airflow"

    headline_variants = [
        f"{target_role} | {top_tech} | Pipelines fiables, orientés impact",
        f"{target_role} | Data pipelines, qualité, observabilité | {top_tech}",
    ]

    role_terms = [t for t in ROLE_KEYWORDS.get(target_role, []) if t not in keywords.get("missing", [])][:4]

    about_lines = [
        f"{target_role}. Je construis des produits data robustes et faciles à consommer.",
        f"Stack: {top_tech}.",
        "Focus: qualité (tests), SLA, observabilité, et coûts.",
        "Je transforme des besoins métier en datasets documentés et réutilisables.",
        "Je sais livrer vite, sans casser la fiabilité.",
    ]
    if role_terms:
        about_lines.insert(2, f"Mots-clés: {', '.join(role_terms)}.")

    about_variant = "\n".join(about_lines[:10])

    exp = (profile.get("experiences") or [])
    bullets: list[str] = []
    if exp:
        first = exp[0]
        base = (first.get("bullets") or [])[:3]
        if base:
            for b in base:
                bullets.append(_polish_bullet(str(b), top_tech))
        else:
            bullets = [
                f"Conçu et maintenu des pipelines de données ({top_tech}) avec des SLA clairs.",
                "Ajouté tests + monitoring pour réduire les incidents et améliorer la confiance.",
                "Optimisé les traitements (incremental, partitioning) pour réduire les temps et coûts.",
            ]
    else:
        bullets = [
            f"Conçu et maintenu des pipelines de données ({top_tech}) avec des SLA clairs.",
            "Ajouté tests + monitoring pour réduire les incidents et améliorer la confiance.",
            "Optimisé les traitements (incremental, partitioning) pour réduire les temps et coûts.",
        ]

    return {
        "headline_variants": headline_variants[:2],
        "about_variant": about_variant.strip(),
        "experience_bullets": bullets[:3],
    }


def _polish_bullet(bullet: str, top_tech: str) -> str:
    b = bullet.strip().lstrip("-• ")
    if not b:
        return b
    if b.endswith("."):
        return b
    if any(k in b.lower() for k in ["built", "designed", "implemented", "reduced", "improved"]):
        return b + "."
    return f"{b} ({top_tech})."


def _openai_rewrites(profile: dict, target_role: str, keywords: dict) -> dict:
    settings = get_settings()
    if not settings.openai_api_key:
        raise RuntimeError("OPENAI_API_KEY manquant")

    client = OpenAI(api_key=settings.openai_api_key)

    prompt = (
        "Tu es un career coach et recruteur senior. Style: humain, court, direct, professionnel. "
        "Pas de phrases génériques (ex: 'As an AI'). Pas de blabla. "
        "Objectif: proposer des réécritures LinkedIn orientées recrutement.\n\n"
        f"Rôle cible: {target_role}\n"
        f"Mots-clés détectés (role): {keywords.get('role', [])}\n"
        f"Mots-clés détectés (tech): {keywords.get('tech', [])}\n"
        f"Mots-clés manquants: {keywords.get('missing', [])}\n\n"
        "Profil extrait:\n"
        f"Headline: {profile.get('headline','')}\n"
        f"About: {profile.get('about','')}\n"
        f"Experiences: {profile.get('experiences', [])}\n\n"
        "Retourne STRICTEMENT un JSON avec les clés: headline_variants (liste de 2 strings), about_variant (string 6-10 lignes), "
        "experience_bullets (liste de 3 bullets pour l'expérience la plus récente)."
    )

    resp = client.responses.create(
        model="gpt-4.1-mini",
        input=prompt,
        temperature=0.2,
    )

    text = resp.output_text
    import json

    return json.loads(text)


def generate_rewrites(profile: dict, target_role: str, keywords: dict) -> dict:
    settings = get_settings()
    if settings.openai_api_key:
        try:
            return _openai_rewrites(profile, target_role, keywords)
        except Exception:
            # Safety: fallback to deterministic rewriting (no fake AI)
            return _rule_based_rewrites(profile, target_role, keywords)

    return _rule_based_rewrites(profile, target_role, keywords)
