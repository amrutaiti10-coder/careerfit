import random

import pytest

from careerfit.data import ROLES, generate_jobs, synthetic_resume
from careerfit.evaluate import run
from careerfit.ghost import ghost_risk
from careerfit.matcher import JobMatcher, split_requirements
from careerfit.skills import extract_skills, related


@pytest.fixture(scope="module")
def matcher():
    return JobMatcher(generate_jobs())


def test_skill_extraction_handles_aliases_and_word_boundaries():
    assert {"scikit-learn", "python", "machine learning"} <= extract_skills("I use sklearn and Python for ML")
    assert "java" not in extract_skills("I know javascript")      # 'java' must not match inside 'javascript'
    assert "c++" in extract_skills("experienced in C++ and Linux")
    assert "pytorch" in related("tensorflow")


def test_requirement_sections_are_parsed():
    req, pref = split_requirements("Requirements: python, sql. Nice to have: docker, aws.")
    assert req == {"python", "sql"} and pref == {"docker", "aws"}


def test_matching_ranks_correct_role_first(matcher):
    resume = "Skills: sql, excel, python, tableau, data visualization, statistics"
    assert matcher.rank(resume, 1)[0].job.role == "Data Analyst Intern"


def test_related_skill_gets_partial_credit(matcher):
    pytorch_fan = matcher.rank("python, opencv, computer vision, pytorch", 1)[0]
    tf_fan = matcher.rank("python, opencv, computer vision, tensorflow", 1)[0]
    assert tf_fan.adjacent.get("pytorch") == "tensorflow"
    assert pytorch_fan.skill_score > tf_fan.skill_score > 0.5


def test_missing_skills_and_tips_are_reported(matcher):
    m = matcher.rank("python, pandas", 1)[0]
    assert m.missing_required and m.tailoring_tips()


def test_ghost_detector_flags_wishlist_and_passes_real_posting():
    jobs = generate_jobs()
    ghost = next(j for j in jobs if j.role == "ghost" and "Rockstar" in j.title)
    real = next(j for j in jobs if j.role != "ghost")
    assert ghost_risk(ghost.title, ghost.text)["level"] == "high"
    assert ghost_risk(real.title, real.text)["level"] == "low"


def test_ghosts_are_hidden_on_request(matcher):
    resume = "python, java, c++, sql, aws, docker, kubernetes, spark, kafka, tensorflow, pytorch, react, nlp"
    assert all(m.ghost["level"] != "high" for m in matcher.rank(resume, 10, hide_ghosts=True))


def test_skill_gap_lists_learnable_skills(matcher):
    gaps = dict(matcher.skill_gap("python, pandas, numpy"))
    assert gaps and all(isinstance(v, int) for v in gaps.values())


def test_hybrid_beats_text_only_baseline():
    r = run(n_per_role=8)
    assert r["hybrid"]["top1_accuracy"] >= r["tfidf_only"]["top1_accuracy"]
    assert r["hybrid"]["precision@3"] > 0.7
    assert r["ghost_detection"]["flagged_high"] >= 3 and r["ghost_detection"]["false_alarms_on_real"] == 0


def test_synthetic_resume_is_reproducible():
    assert synthetic_resume("MLOps Intern", random.Random(1)) == synthetic_resume("MLOps Intern", random.Random(1))
    assert set(ROLES) >= {"MLOps Intern"}
