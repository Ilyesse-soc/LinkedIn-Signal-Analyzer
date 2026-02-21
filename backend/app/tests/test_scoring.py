from __future__ import annotations

from app.services.extraction import extract_from_text
from app.services.keywords import extract_keywords
from app.services.recommendations import build_recommendations
from app.services.scoring import score_clarity, score_consistency, score_credibility, score_searchability


SAMPLE_TEXT = """Data Engineer | SQL | Python | Airflow

About
I build reliable data pipelines and analytics-ready datasets.
Focus on quality, observability, and cost.

Experience
Senior Data Engineer
Acme Corp
2022 - Present
- Built ELT pipelines in Airflow + dbt for 20+ sources
- Reduced pipeline runtime from 4h to 45min by incremental loads
- Improved data quality with tests and monitoring

Skills
Python, SQL, Airflow, dbt, Spark, AWS
"""


def test_end_to_end_scoring(monkeypatch):
    # Avoid heavy model downloads during unit tests
    monkeypatch.setattr("app.services.embeddings.get_embedder", lambda: None)

    profile = extract_from_text(SAMPLE_TEXT)
    keywords = extract_keywords(profile, "Data Engineer")

    clarity, _ = score_clarity(profile)
    consistency, _ = score_consistency(profile, "Data Engineer")
    searchability, _ = score_searchability(profile, "Data Engineer", keywords)
    credibility, _ = score_credibility(profile)

    for s in [clarity, consistency, searchability, credibility]:
        assert 0 <= s <= 100

    scores = {
        "clarity": {"score": clarity, "breakdown": {}},
        "consistency": {"score": consistency, "breakdown": {}},
        "searchability": {"score": searchability, "breakdown": {}},
        "credibility": {"score": credibility, "breakdown": {}},
    }

    recs = build_recommendations(profile, "Data Engineer", keywords, scores)
    assert isinstance(recs, list)
    assert all("title" in r and "fix" in r for r in recs)
