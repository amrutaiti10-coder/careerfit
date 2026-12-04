# CareerFit 🎯

[![CI](https://github.com/amrutaiti10-coder/careerfit/actions/workflows/ci.yml/badge.svg)](https://github.com/amrutaiti10-coder/careerfit/actions)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)

A **resume-to-job matching engine that explains itself**. Instead of a single opaque score, it tells you
*why* you match, *what's missing*, *how to reword your resume*, *which skills to learn next*, and which postings
look like **ghost jobs** (wish-lists and buzzword soup rather than real openings).

## What it does

| Feature | How |
|---|---|
| **Skill extraction** | 50-skill taxonomy with aliases and word-boundary matching (`sklearn` → scikit-learn, `java` ≠ `javascript`) |
| **Smart fit score** | 70% skill fit (required 75% / preferred 25%) + 30% TF-IDF similarity |
| **Partial credit for related skills** | Knows TensorFlow and the job wants PyTorch? You get half credit plus a tailoring tip |
| **Skill-gap analysis** | The most common missing skills across your best matches, i.e. what to learn next |
| **Ghost-job detector** | Flags entry-level roles asking for 8+ years, 12+ required skills, buzzwords, no duties, no pay info |
| **Interfaces** | CLI, Streamlit app (also checks any job description you paste), PDF resume support |

## Results (synthetic resumes with a known true role)

120 generated resumes (15 per role family; each keeps ~75% of a role's skills plus 3 unrelated skills as noise):

| Ranker | Top-1 role accuracy | Precision@3 |
|---|---|---|
| TF-IDF text similarity only | 91.7% | 87.5% |
| **CareerFit (skills + text)** | **96.7%** | **94.7%** |

Ghost-job detector: flagged **3 of 4** deliberately suspicious postings as high risk, with **0 of 32** genuine postings flagged.
The one it rated only medium risk was a two-sentence placeholder posting.

**A bug the evaluation caught:** a posting with no recognisable requirements was scoring a *perfect* skill fit (empty
requirement set → 100% covered) and topped every ranking. The first evaluation run showed accuracy collapsing to 33%;
the fix is a one-liner plus a regression test.

> The job postings and resumes are synthetic, so accuracy figures show the method works, not how it will perform on
> your real job board. The skill taxonomy covers tech roles only. Try it on your own resume and postings.

## Quick start
```bash
git clone https://github.com/amrutaiti10-coder/careerfit && cd careerfit
pip install -e ".[dev,ui]"
python -m pytest -q                                     # 10 tests
python -m careerfit.evaluate                            # reproduces the table
python -m careerfit.cli examples/sample_resume.txt      # try the CLI
python -m streamlit run app.py                          # web app
```
```
#1  ML Engineer Intern @ Brightpath AI   fit 70%  (skills 88%, text 28%)
   matched: git, numpy, pandas, python, scikit-learn, sql
   tip: You list scikit-learn; this role wants machine learning. Mention how your scikit-learn experience transfers.
Learn next (most common gaps across your best matches): machine learning (4), transformers (4), llm (4), rest api (2)
```

## Project structure
```
src/careerfit/  skills.py · data.py · matcher.py · ghost.py · evaluate.py · cli.py
app.py          Streamlit UI (match my resume / check a job posting)
tests/          pytest suite
```

## Next steps
Scrape or import real postings, embed text with sentence transformers, learn the weights from application outcomes.

## License
MIT
