"""Heuristic 'ghost job' risk score: postings that look like wish-lists, buzzword soup or placeholders rather than real openings."""
from __future__ import annotations

import re

from .skills import extract_skills

BUZZ = ["rockstar", "ninja", "guru", "wizard", "fast-paced", "wear many hats", "self-starter", "hit the ground running",
        "unlimited", "dynamic team", "disruptive"]
ENTRY = re.compile(r"\b(intern|internship|junior|entry[- ]level|graduate|trainee)\b", re.I)
YEARS = re.compile(r"(\d{1,2})\s*\+?\s*years?", re.I)


def ghost_risk(title: str, text: str) -> dict:
    reasons, score = [], 0.0
    low = text.lower()
    years = [int(y) for y in YEARS.findall(text)]
    if years and ENTRY.search(title + " " + text) and max(years) >= 3:
        score += 0.35
        reasons.append(f"asks for {max(years)}+ years of experience in an entry-level role")
    n_skills = len(extract_skills(text))
    if n_skills >= 12:
        score += 0.2
        reasons.append(f"lists {n_skills} different required skills (a wish-list, not a role)")
    buzz = [b for b in BUZZ if b in low]
    if buzz:
        score += min(0.25, 0.08 * len(buzz))
        reasons.append("buzzwords: " + ", ".join(buzz[:4]))
    if "responsibilit" not in low and not re.search(r"\b(you will|build|develop|design|work on)\b", low):
        score += 0.15
        reasons.append("no description of what you would actually do")
    if len(text.split()) < 40:
        score += 0.15
        reasons.append("extremely short posting")
    if not re.search(r"stipend|salary|compensation|paid|\$|₹|£|€", low):
        score += 0.05
        reasons.append("no pay information")
    score = min(1.0, round(score, 2))
    return {"risk": score, "level": "high" if score >= 0.55 else "medium" if score >= 0.3 else "low", "reasons": reasons}
