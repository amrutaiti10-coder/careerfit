"""Skill taxonomy: canonical skills, their aliases, and which skills are close cousins of each other."""
from __future__ import annotations

import re

SKILLS: dict[str, list[str]] = {
    "python": ["python"], "sql": ["sql", "mysql", "postgres"], "postgresql": ["postgresql", "postgres"],
    "machine learning": ["machine learning", "ml"], "deep learning": ["deep learning"],
    "scikit-learn": ["scikit-learn", "sklearn", "scikit learn"], "numpy": ["numpy"], "pandas": ["pandas"],
    "pytorch": ["pytorch", "torch"], "tensorflow": ["tensorflow", "keras"], "statistics": ["statistics", "statistical"],
    "nlp": ["nlp", "natural language processing"], "llm": ["llm", "llms", "large language model", "large language models"],
    "transformers": ["transformers", "bert", "huggingface", "hugging face"],
    "rag": ["rag", "retrieval-augmented generation", "retrieval augmented generation"],
    "prompt engineering": ["prompt engineering", "prompt design"], "vector search": ["vector search", "faiss", "embeddings", "vector database"],
    "computer vision": ["computer vision", "image processing"], "opencv": ["opencv"], "cnn": ["cnn", "cnns", "convolutional"],
    "fastapi": ["fastapi"], "flask": ["flask"], "django": ["django"], "rest api": ["rest api", "rest apis", "restful"],
    "docker": ["docker", "containers"], "kubernetes": ["kubernetes", "k8s"], "ci/cd": ["ci/cd", "github actions", "jenkins", "continuous integration"],
    "aws": ["aws", "amazon web services"], "gcp": ["gcp", "google cloud"], "azure": ["azure"],
    "mlflow": ["mlflow"], "monitoring": ["monitoring", "observability", "prometheus", "grafana"], "git": ["git", "github"],
    "javascript": ["javascript", "js"], "typescript": ["typescript"], "react": ["react", "reactjs"], "html": ["html", "html5"], "css": ["css", "css3"],
    "redis": ["redis"], "excel": ["excel", "spreadsheets"], "tableau": ["tableau"], "power bi": ["power bi", "powerbi"],
    "data visualization": ["data visualization", "data visualisation", "matplotlib", "seaborn", "dashboards"],
    "spark": ["spark", "pyspark"], "etl": ["etl", "data pipelines", "data pipeline"], "airflow": ["airflow"], "kafka": ["kafka"],
    "java": ["java"], "c++": ["c++"], "linux": ["linux", "bash"],
}

# Skills in the same family are partial substitutes (someone who knows TensorFlow can pick up PyTorch quickly).
FAMILIES = [
    {"pytorch", "tensorflow", "deep learning"}, {"aws", "gcp", "azure"}, {"docker", "kubernetes"},
    {"tableau", "power bi", "data visualization"}, {"sql", "postgresql"}, {"fastapi", "flask", "django", "rest api"},
    {"nlp", "llm", "transformers", "rag", "prompt engineering", "vector search"},
    {"computer vision", "opencv", "cnn"}, {"machine learning", "scikit-learn", "statistics"},
    {"spark", "etl", "airflow", "kafka"}, {"javascript", "typescript", "react"},
]

_PATTERNS = {
    skill: re.compile(r"(?<![a-z0-9+#])(?:" + "|".join(re.escape(a) for a in aliases) + r")(?![a-z0-9+#])", re.I)
    for skill, aliases in SKILLS.items()
}


def extract_skills(text: str) -> set[str]:
    return {skill for skill, pat in _PATTERNS.items() if pat.search(text)}


def related(skill: str) -> set[str]:
    out: set[str] = set()
    for fam in FAMILIES:
        if skill in fam:
            out |= fam - {skill}
    return out
