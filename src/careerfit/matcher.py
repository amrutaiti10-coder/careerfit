from __future__ import annotations

import re
from dataclasses import dataclass, field

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

from .data import Job
from .ghost import ghost_risk
from .skills import extract_skills, related


def split_requirements(text: str) -> tuple[set[str], set[str]]:
    """Return (required, preferred) skills. Falls back to 'everything is required' if no sections exist."""
    m_req = re.search(r"requirements?:(.*?)(?:nice to have:|preferred:|bonus:|$)", text, re.I | re.S)
    m_pref = re.search(r"(?:nice to have|preferred|bonus):(.*?)(?:requirements?:|$)", text, re.I | re.S)
    if m_req:
        req = extract_skills(m_req.group(1))
        pref = extract_skills(m_pref.group(1)) if m_pref else set()
        return req, pref - req
    return extract_skills(text), set()


def _coverage(needed: set[str], have: set[str]) -> tuple[float, set[str], set[str], dict[str, str]]:
    if not needed:
        return 1.0, set(), set(), {}
    matched = needed & have
    credit, adjacent = float(len(matched)), {}
    for skill in needed - matched:
        cousins = related(skill) & have
        if cousins:
            credit += 0.5
            adjacent[skill] = sorted(cousins)[0]
    return credit / len(needed), matched, needed - matched - set(adjacent), adjacent


@dataclass
class Match:
    job: Job
    score: float
    skill_score: float
    text_score: float
    matched: list[str]
    missing_required: list[str]
    adjacent: dict[str, str]
    missing_preferred: list[str]
    ghost: dict = field(default_factory=dict)

    def tailoring_tips(self) -> list[str]:
        tips = [f"You list {have}; this role wants {need}. Mention how your {have} experience transfers."
                for need, have in self.adjacent.items()]
        tips += [f"Add a project or coursework example showing {s}." for s in self.missing_required[:3]]
        return tips


class JobMatcher:
    """final = 0.7 · skill fit (required 75% / preferred 25%, with partial credit for related skills) + 0.3 · TF-IDF text similarity."""

    def __init__(self, jobs: list[Job], skill_weight: float = 0.7):
        self.jobs, self.w = jobs, skill_weight
        self.parsed = [split_requirements(j.text) for j in jobs]
        self.tfidf = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), sublinear_tf=True).fit([j.text for j in jobs])
        self.job_vecs = self.tfidf.transform([j.text for j in jobs])

    def rank(self, resume_text: str, top_k: int = 5, hide_ghosts: bool = False) -> list[Match]:
        have = extract_skills(resume_text)
        sims = (self.job_vecs @ self.tfidf.transform([resume_text]).T).toarray().ravel()
        out = []
        for job, (req, pref), sim in zip(self.jobs, self.parsed, sims):
            r_cov, r_match, r_miss, r_adj = _coverage(req, have)
            p_cov, p_match, p_miss, _ = _coverage(pref, have)
            if not req:      # no recognisable requirements: fit cannot be established, so don't reward it
                r_cov = p_cov = 0.0
            skill = 0.75 * r_cov + 0.25 * p_cov if pref else r_cov
            score = self.w * skill + (1 - self.w) * float(sim)
            ghost = ghost_risk(job.title, job.text)
            if ghost["level"] == "high":
                score *= 0.6  # suspicious postings are pushed down the list
            out.append(Match(job, round(score, 4), round(skill, 4), round(float(sim), 4), sorted(r_match | p_match),
                             sorted(r_miss), r_adj, sorted(p_miss), ghost))
        out.sort(key=lambda m: -m.score)
        if hide_ghosts:
            out = [m for m in out if m.ghost["level"] != "high"]
        return out[:top_k]

    def skill_gap(self, resume_text: str, top_n: int = 5, pool: int = 10) -> list[tuple[str, int]]:
        """Which missing skills appear most often across the best-matching jobs? Learn these next."""
        from collections import Counter
        c: Counter = Counter()
        for m in self.rank(resume_text, top_k=pool, hide_ghosts=True):
            c.update(m.missing_required + list(m.adjacent))
        return c.most_common(top_n)
