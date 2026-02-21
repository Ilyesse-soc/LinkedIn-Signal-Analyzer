from __future__ import annotations

import re
from typing import Any

from app.services.redaction import redact_text


SECTION_RE = re.compile(r"^(about|experience|projects|skills)\s*$", re.IGNORECASE)


def _split_sections(text: str) -> dict[str, list[str]]:
    lines = [ln.rstrip() for ln in text.splitlines()]
    sections: dict[str, list[str]] = {"_preamble": []}
    current = "_preamble"
    for ln in lines:
        if SECTION_RE.match(ln.strip()):
            current = ln.strip().lower()
            sections.setdefault(current, [])
            continue
        sections.setdefault(current, []).append(ln)
    return sections


def extract_from_text(profile_text: str) -> dict[str, Any]:
    safe_text = redact_text(profile_text.strip())
    sections = _split_sections(safe_text)

    preamble = [ln for ln in sections.get("_preamble", []) if ln.strip()]
    headline = preamble[0].strip() if preamble else ""

    about = "\n".join([ln for ln in sections.get("about", []) if ln.strip()]).strip()

    exp_lines = [ln for ln in sections.get("experience", []) if ln.strip()]
    experiences: list[dict[str, Any]] = []
    if exp_lines:
        current: dict[str, Any] | None = None
        for ln in exp_lines:
            if re.match(r"^[A-Z].{2,80}$", ln) and (current is None or current.get("title")):
                if current:
                    experiences.append(current)
                current = {"title": ln.strip(), "company": "", "dates": "", "bullets": []}
                continue
            if current is None:
                current = {"title": "", "company": "", "dates": "", "bullets": []}

            if current.get("company") == "" and len(ln) <= 80:
                current["company"] = ln.strip()
            elif current.get("dates") == "" and re.search(r"\b\d{4}\b", ln):
                current["dates"] = ln.strip()
            else:
                bullet = ln.strip().lstrip("-• ")
                if bullet:
                    current["bullets"].append(bullet)

        if current:
            experiences.append(current)

    project_lines = [ln for ln in sections.get("projects", []) if ln.strip()]
    projects: list[dict[str, Any]] = []
    for ln in project_lines:
        txt = ln.strip().lstrip("-• ")
        if txt:
            projects.append({"name": txt, "description": ""})

    skills_lines = [ln for ln in sections.get("skills", []) if ln.strip()]
    skills: list[str] = []
    for ln in skills_lines:
        parts = [p.strip() for p in re.split(r"[,;]", ln) if p.strip()]
        skills.extend(parts)

    return {
        "headline": headline,
        "about": about,
        "experiences": experiences,
        "projects": projects,
        "skills": sorted(list({s for s in skills if s})),
    }


def extract_from_json(profile_json: dict[str, Any]) -> dict[str, Any]:
    safe = {k: v for k, v in profile_json.items()}

    headline = redact_text(str(safe.get("headline") or "")).strip()
    about = redact_text(str(safe.get("about") or "")).strip()

    experiences_raw = safe.get("experiences") or []
    projects_raw = safe.get("projects") or []
    skills_raw = safe.get("skills") or []

    experiences: list[dict[str, Any]] = []
    if isinstance(experiences_raw, list):
        for item in experiences_raw:
            if isinstance(item, dict):
                experiences.append(
                    {
                        "title": redact_text(str(item.get("title") or "")).strip(),
                        "company": redact_text(str(item.get("company") or "")).strip(),
                        "dates": str(item.get("dates") or "").strip(),
                        "bullets": [redact_text(str(b)).strip() for b in (item.get("bullets") or []) if str(b).strip()],
                    }
                )

    projects: list[dict[str, Any]] = []
    if isinstance(projects_raw, list):
        for item in projects_raw:
            if isinstance(item, dict):
                projects.append(
                    {
                        "name": redact_text(str(item.get("name") or "")).strip(),
                        "description": redact_text(str(item.get("description") or "")).strip(),
                    }
                )
            else:
                txt = redact_text(str(item)).strip()
                if txt:
                    projects.append({"name": txt, "description": ""})

    skills: list[str] = []
    if isinstance(skills_raw, list):
        skills = [redact_text(str(s)).strip() for s in skills_raw if str(s).strip()]
    elif isinstance(skills_raw, str):
        skills = [redact_text(s).strip() for s in re.split(r"[,;]", skills_raw) if s.strip()]

    return {
        "headline": headline,
        "about": about,
        "experiences": experiences,
        "projects": projects,
        "skills": sorted(list({s for s in skills if s})),
    }
