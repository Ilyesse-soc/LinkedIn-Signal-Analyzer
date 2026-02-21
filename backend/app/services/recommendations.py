from __future__ import annotations

from app.services.role_taxonomy import ROLE_KEYWORDS


def build_recommendations(profile: dict, target_role: str, keywords: dict, scores: dict) -> list[dict]:
    recs: list[dict] = []

    headline = (profile.get("headline") or "").strip()
    about = (profile.get("about") or "").strip()
    missing = keywords.get("missing", [])

    if len(headline) < 30 or (target_role.lower() not in headline.lower() and missing):
        top_terms = [t for t in ROLE_KEYWORDS.get(target_role, []) if t not in missing][:3]
        recs.append(
            {
                "title": "Headline: rendre le rôle explicite",
                "reason": "Les recruteurs scannent d’abord le headline. S’il ne dit pas clairement ce que vous faites, vous perdez des recherches et des clics.",
                "fix": f"Inclure le rôle cible + 2 compétences clés + un signal de preuve (ex: scale, perf, coût).",
                "example": f"{target_role} | {', '.join(top_terms) or 'SQL, Python, Airflow'} | Pipelines fiables, orientés impact",
            }
        )

    about_lines = [ln for ln in about.splitlines() if ln.strip()]
    if len(about_lines) == 0:
        recs.append(
            {
                "title": "About: ajouter un résumé court",
                "reason": "Sans About, on ne comprend ni votre périmètre, ni vos enjeux, ni votre niveau.",
                "fix": "Ajouter 6–10 lignes: spécialité, stack, types de données, impacts, et ce que vous cherchez.",
                "example": "Data Engineer. Je construis des pipelines ETL/ELT et des modèles analytiques fiables.\nStack: SQL, Python, Airflow, dbt.\nFocus: qualité, observabilité, coûts, time-to-data.\nJe transforme des besoins métier en datasets exploitables, documentés et testés.\nJe cherche un rôle où la donnée est un produit, pas un projet.\n",
            }
        )
    elif len(about_lines) > 10:
        recs.append(
            {
                "title": "About: raccourcir pour être scannable",
                "reason": "Un About trop long est rarement lu. Les points clés doivent tenir en 10 lignes.",
                "fix": "Couper les répétitions, garder: rôle, stack, 2–3 preuves, domaines, objectif.",
                "example": "Je construis des pipelines de données robustes (batch/stream).\nSQL + Python, orchestration Airflow, transformations dbt.\nJ’optimise la fiabilité (tests, SLA) et les coûts.\nJe mesure l’impact: latence, disponibilité, temps de traitement.\n",
            }
        )

    credibility = scores["credibility"]["score"] if isinstance(scores.get("credibility"), dict) else None
    if credibility is not None and credibility < 65:
        recs.append(
            {
                "title": "Expériences: ajouter des preuves (chiffres, outcomes)",
                "reason": "Les affirmations sans preuves sont filtrées. Les métriques rendent vos bullets crédibles et comparables.",
                "fix": "Pour chaque mission: action + impact + contexte + tech. Au moins 1 métrique par expérience récente.",
                "example": "Réduit le temps de chargement de 4h → 45min en refactorisant les jobs Spark (partitioning + incremental).",
            }
        )

    if missing:
        recs.append(
            {
                "title": "Searchability: combler les mots-clés manquants",
                "reason": "Les ATS et recherches LinkedIn sont mot-clé-driven. Sans couverture minimale, vous êtes invisibles.",
                "fix": "Ajouter les termes manquants là où c’est vrai: headline, about, bullets, skills.",
                "example": f"Mots-clés à intégrer: {', '.join(missing[:6])}",
            }
        )

    return recs[:6]
