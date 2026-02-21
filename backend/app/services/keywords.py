from __future__ import annotations

import re

from app.services.role_taxonomy import ROLE_KEYWORDS, TECH_KEYWORDS


def _normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text.lower()).strip()


def extract_keywords(profile: dict, target_role: str) -> dict:
    all_text = "\n".join(
        [
            profile.get("headline", ""),
            profile.get("about", ""),
            " ".join(profile.get("skills", []) or []),
        ]
        + [
            " ".join((e.get("title", ""), e.get("company", ""), " ".join(e.get("bullets", []) or [])))
            for e in (profile.get("experiences", []) or [])
        ]
    )

    text = _normalize(all_text)

    role_kw = ROLE_KEYWORDS.get(target_role, [target_role.lower()])
    role_hits = [k for k in role_kw if k in text]

    tech_hits = []
    for k in TECH_KEYWORDS:
        if re.search(rf"\b{re.escape(k)}\b", text):
            tech_hits.append(k)

    missing = [k for k in role_kw if k not in role_hits and k not in tech_hits]

    return {
        "role": sorted(list(dict.fromkeys(role_hits))),
        "tech": sorted(list(dict.fromkeys(tech_hits))),
        "missing": sorted(list(dict.fromkeys(missing)))[:15],
    }
