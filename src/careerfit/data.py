"""Synthetic job-postings dataset (8 role families × several companies, plus deliberately suspicious 'ghost' postings)."""
from __future__ import annotations

import random
from dataclasses import dataclass

ROLES = {
    "ML Engineer Intern": dict(req=["python", "machine learning", "scikit-learn", "numpy", "pandas"], pref=["pytorch", "sql", "git", "statistics"],
                               resp=["train and evaluate models", "clean and explore datasets", "run experiments and report results"]),
    "GenAI / NLP Intern": dict(req=["python", "nlp", "llm", "transformers"], pref=["rag", "pytorch", "fastapi", "vector search", "prompt engineering"],
                               resp=["build retrieval and question-answering prototypes", "evaluate language model outputs", "ship small LLM features"]),
    "Computer Vision Intern": dict(req=["python", "computer vision", "opencv", "pytorch"], pref=["cnn", "tensorflow", "docker"],
                                   resp=["train image classifiers", "build data augmentation pipelines", "benchmark model accuracy"]),
    "Data Analyst Intern": dict(req=["sql", "excel", "python", "data visualization"], pref=["tableau", "power bi", "statistics", "pandas"],
                                resp=["build dashboards", "answer business questions with data", "automate weekly reports"]),
    "MLOps Intern": dict(req=["python", "docker", "ci/cd", "aws"], pref=["kubernetes", "mlflow", "fastapi", "monitoring"],
                         resp=["containerise models", "set up CI pipelines", "monitor deployed services"]),
    "Backend Developer Intern": dict(req=["python", "fastapi", "sql", "rest api"], pref=["docker", "postgresql", "redis", "aws"],
                                     resp=["design REST endpoints", "write database queries", "add tests and documentation"]),
    "Frontend Developer Intern": dict(req=["javascript", "react", "html", "css"], pref=["typescript", "rest api", "git"],
                                      resp=["build responsive interfaces", "integrate APIs", "fix UI bugs"]),
    "Data Engineer Intern": dict(req=["python", "sql", "spark", "etl"], pref=["airflow", "aws", "docker", "kafka"],
                                 resp=["build data pipelines", "optimise slow queries", "monitor pipeline health"]),
}
COMPANIES = ["Northwind Labs", "Brightpath AI", "Cobalt Systems", "Lumen Analytics", "Quanta Works", "Helix Digital"]


@dataclass
class Job:
    id: int
    title: str
    company: str
    role: str
    text: str


def generate_jobs(seed: int = 11) -> list[Job]:
    rng = random.Random(seed)
    jobs = []
    for role, spec in ROLES.items():
        for company in rng.sample(COMPANIES, 4):
            req = list(spec["req"])
            pref = rng.sample(spec["pref"], k=max(2, len(spec["pref"]) - 1))
            text = (f"{company} is hiring a {role}. Responsibilities: " + "; ".join(spec["resp"]) + ". "
                    f"Requirements: {', '.join(req)}. Nice to have: {', '.join(pref)}. "
                    f"Stipend provided. Location: hybrid. You will work closely with a mentor.")
            jobs.append(Job(len(jobs), role, company, role, text))
    ghosts = [
        ("AI Rockstar Ninja Intern", "Disruptive Ventures", "We are a fast-paced startup looking for a self-starter rockstar who can wear many hats. "
         "Requirements: 8+ years of experience, python, java, c++, sql, aws, gcp, azure, docker, kubernetes, tensorflow, pytorch, spark, kafka, airflow, react, "
         "machine learning, nlp, computer vision. Unlimited growth potential!"),
        ("Junior Data Guru", "Apex Global", "Join our dynamic team! Looking for a data guru ninja. 5+ years experience required for this junior role. "
         "Must know python, sql, tableau, power bi, spark, etl, aws, machine learning, statistics."),
        ("Machine Learning Intern", "TalentPool Inc", "Great opportunity. Apply now."),
        ("Senior Wizard Intern", "Stellar Hub", "Rockstar needed to hit the ground running in a fast-paced environment. 10+ years of python, java, react, kubernetes, "
         "docker, aws, sql, nlp, spark, kafka, c++, tensorflow."),
    ]
    for title, company, text in ghosts:
        jobs.append(Job(len(jobs), title, company, "ghost", text))
    return jobs


def synthetic_resume(role: str, rng: random.Random, keep: float = 0.75, noise: int = 3) -> str:
    spec = ROLES[role]
    pool = spec["req"] + spec["pref"]
    skills = rng.sample(pool, k=max(3, int(len(pool) * keep)))
    others = [s for r in ROLES.values() for s in r["req"] + r["pref"] if s not in pool]
    skills += rng.sample(others, noise)
    rng.shuffle(skills)
    return ("Final-year engineering student. Projects: built and deployed applications as part of coursework and personal work. "
            f"Technical skills: {', '.join(skills)}. Strong communicator who enjoys learning quickly.")
