"""Sanity-check the matcher on synthetic resumes whose true role family is known.

    python -m careerfit.evaluate
"""
from __future__ import annotations

import random

from sklearn.feature_extraction.text import TfidfVectorizer

from .data import ROLES, generate_jobs, synthetic_resume
from .ghost import ghost_risk
from .matcher import JobMatcher


def run(n_per_role: int = 15, seed: int = 5) -> dict:
    jobs = generate_jobs()
    matcher = JobMatcher(jobs)
    tfidf_only = JobMatcher(jobs, skill_weight=0.0)
    rng = random.Random(seed)
    res = {"hybrid": [0, 0], "tfidf_only": [0, 0], "n": 0}
    for role in ROLES:
        for _ in range(n_per_role):
            resume = synthetic_resume(role, rng)
            for name, m in (("hybrid", matcher), ("tfidf_only", tfidf_only)):
                top = m.rank(resume, top_k=3)
                res[name][0] += top[0].job.role == role
                res[name][1] += sum(x.job.role == role for x in top) / 3
            res["n"] += 1
    n = res["n"]
    out = {k: {"top1_accuracy": res[k][0] / n, "precision@3": res[k][1] / n} for k in ("hybrid", "tfidf_only")}
    ghosts = [ghost_risk(j.title, j.text) for j in jobs]
    real = [g for j, g in zip(jobs, ghosts) if j.role != "ghost"]
    fake = [g for j, g in zip(jobs, ghosts) if j.role == "ghost"]
    out["ghost_detection"] = {"flagged_high": sum(g["level"] == "high" for g in fake), "of_ghost": len(fake),
                               "false_alarms_on_real": sum(g["level"] != "low" for g in real), "of_real": len(real)}
    out["n_resumes"] = n
    return out


if __name__ == "__main__":
    r = run()
    print(f"{r['n_resumes']} synthetic resumes across {len(ROLES)} role families\n")
    print(f"{'ranker':22s} {'top-1 role acc':>15s} {'precision@3':>13s}")
    for k, label in (("tfidf_only", "TF-IDF text only"), ("hybrid", "CareerFit (skills+text)")):
        print(f"{label:22s} {r[k]['top1_accuracy']:15.1%} {r[k]['precision@3']:13.1%}")
    g = r["ghost_detection"]
    print(f"\nghost-job detector: flagged {g['flagged_high']}/{g['of_ghost']} suspicious postings as HIGH risk; "
          f"{g['false_alarms_on_real']}/{g['of_real']} genuine postings flagged at all")
