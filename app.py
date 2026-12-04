"""Streamlit UI:  python -m streamlit run app.py"""
import streamlit as st

from careerfit.data import generate_jobs
from careerfit.ghost import ghost_risk
from careerfit.matcher import JobMatcher
from careerfit.skills import extract_skills

st.set_page_config(page_title="CareerFit", page_icon="🎯", layout="wide")
st.title("🎯 CareerFit: resume ↔ job matching with explanations")
st.caption("See why you match, what's missing, which skills to learn next, and which postings look like ghost jobs.")

DEFAULT = ("Final-year AIML student. Skills: python, pandas, numpy, scikit-learn, tensorflow, nlp, fastapi, git, sql. "
           "Projects: RAG question answering with hybrid search, churn prediction API, recommender system.")


@st.cache_resource
def load():
    return JobMatcher(generate_jobs())


matcher = load()
tab1, tab2 = st.tabs(["Match my resume", "Check a job posting"])
with tab1:
    resume = st.text_area("Paste your resume text", DEFAULT, height=160)
    hide = st.checkbox("Hide suspicious (ghost) postings", True)
    st.write("**Skills detected:**", ", ".join(sorted(extract_skills(resume))) or "none")
    for i, m in enumerate(matcher.rank(resume, 5, hide_ghosts=hide), 1):
        with st.expander(f"#{i}  {m.job.title} @ {m.job.company}: fit {m.score:.0%}", expanded=i == 1):
            c1, c2 = st.columns(2)
            c1.progress(min(1.0, m.skill_score), text=f"Skill fit {m.skill_score:.0%}")
            c2.progress(min(1.0, m.text_score), text=f"Text similarity {m.text_score:.0%}")
            st.write("✅ **Matched:**", ", ".join(m.matched) or "-")
            if m.missing_required:
                st.write("❌ **Missing required:**", ", ".join(m.missing_required))
            for tip in m.tailoring_tips()[:3]:
                st.info(tip)
            if m.ghost["level"] != "low":
                st.warning(f"Ghost-job risk {m.ghost['level']}: " + "; ".join(m.ghost["reasons"]))
    st.subheader("📚 Learn next")
    st.write(", ".join(f"**{s}** (gap in {n} jobs)" for s, n in matcher.skill_gap(resume)) or "You're well covered!")
with tab2:
    title = st.text_input("Job title", "Machine Learning Intern")
    posting = st.text_area("Paste a job description", height=200)
    if posting:
        g = ghost_risk(title, posting)
        (st.error if g["level"] == "high" else st.warning if g["level"] == "medium" else st.success)(
            f"Ghost-job risk: {g['level'].upper()} ({g['risk']:.0%})")
        for r in g["reasons"]:
            st.write("•", r)
