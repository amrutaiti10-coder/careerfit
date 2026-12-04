"""    careerfit resume.txt            (also .md / .pdf)"""
from __future__ import annotations

import argparse
from pathlib import Path

from .data import generate_jobs
from .matcher import JobMatcher


def read_resume(path: str) -> str:
    p = Path(path)
    if p.suffix.lower() == ".pdf":
        from pypdf import PdfReader
        return "\n".join((pg.extract_text() or "") for pg in PdfReader(str(p)).pages)
    return p.read_text(encoding="utf-8", errors="ignore")


def main(argv=None):
    ap = argparse.ArgumentParser(prog="careerfit", description="Match a resume to jobs, explain gaps, flag ghost postings")
    ap.add_argument("resume")
    ap.add_argument("--top", type=int, default=5)
    ap.add_argument("--show-ghosts", action="store_true", help="include suspicious postings in the ranking")
    a = ap.parse_args(argv)
    text = read_resume(a.resume)
    matcher = JobMatcher(generate_jobs())
    for i, m in enumerate(matcher.rank(text, a.top, hide_ghosts=not a.show_ghosts), 1):
        print(f"\n#{i}  {m.job.title} @ {m.job.company}   fit {m.score:.0%}  (skills {m.skill_score:.0%}, text {m.text_score:.0%})")
        print("   matched:", ", ".join(m.matched) or "-")
        if m.missing_required:
            print("   missing required:", ", ".join(m.missing_required))
        for tip in m.tailoring_tips()[:3]:
            print("   tip:", tip)
        if m.ghost["level"] != "low":
            print(f"   ⚠ ghost-job risk {m.ghost['level']}: " + "; ".join(m.ghost["reasons"][:2]))
    print("\nLearn next (most common gaps across your best matches):",
          ", ".join(f"{s} ({n})" for s, n in matcher.skill_gap(text)) or "nothing, you're well covered")


if __name__ == "__main__":
    main()
