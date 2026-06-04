# JobMatch AI

Resume-aware job discovery, ranking, and apply planning built as a production-shaped Streamlit application.

[![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)](#)
[![Streamlit](https://img.shields.io/badge/Streamlit-App-FF4B4B?logo=streamlit&logoColor=white)](#)
[![SQLite](https://img.shields.io/badge/SQLite-History-003B57?logo=sqlite&logoColor=white)](#)
[![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?logo=docker&logoColor=white)](#)

## Links

- Local app: [http://localhost:8502](http://localhost:8502)
- GitHub repo: [https://github.com/Anishhar03/Job_match_ai](https://github.com/Anishhar03/Job_match_ai)
- One-click Streamlit deployment: [Deploy on Streamlit Cloud](https://share.streamlit.io/deploy?repository=https://github.com/Anishhar03/Job_match_ai&branch=main&mainModule=app.py)
- Render deployment: [Deploy on Render](https://render.com/deploy?repo=https://github.com/Anishhar03/Job_match_ai)

## What It Does

JobMatch AI reads a resume, extracts candidate signals, searches job sources, ranks roles by fit, and gives a practical apply plan for each match.

It uses the architecture patterns from AIApply, LoopCV, and Dripify:

- **AIApply pattern:** parse candidate facts, understand jobs, and avoid unsupported claims.
- **LoopCV pattern:** search repeatedly, dedupe jobs, rank matches, and preserve search history.
- **Dripify pattern:** keep automation modular, observable, provider-aware, and safe.

## Product Features

- PDF and text resume parsing.
- Candidate profile extraction: name, contact, skills, roles, projects, education, and estimated experience.
- Live RemoteOK job source.
- Authenticated custom job API adapter with Bearer-token support.
- Local fallback job bank for demos and provider outages.
- Explainable match scoring with score breakdowns.
- Missing-skill detection and apply-plan generation.
- SQLite search history.
- CSV export of ranked jobs.
- Docker, Render, and Streamlit Cloud deployment assets.
- Full project documentation in [`project_docs`](project_docs/README.md).

## Architecture

```mermaid
flowchart LR
    A["Resume PDF/Text"] --> B["resume.py parser"]
    B --> C["CandidateProfile"]
    D["RemoteOK / Custom API / Fallback"] --> E["search.py provider adapters"]
    E --> F["JobPosting records"]
    C --> G["scoring.py"]
    F --> G
    G --> H["MatchResult list"]
    H --> I["Streamlit dashboard"]
    H --> J["SQLite search history"]
    H --> K["CSV export"]
```

## Quick Start

Windows PowerShell:

```powershell
cd "C:\Users\aniskuku\Downloads\leokb test\jobmatch-ai"
& "C:\Users\aniskuku\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe" -m streamlit run app.py --server.port 8502
```

Generic Python:

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py --server.port 8502
```

Open:

```text
http://localhost:8502
```

## Configuration

`.env` is ignored by Git. Use `.env.example` as the template:

```text
JOBMATCH_API_KEY=your_provider_api_key_here
JOBMATCH_PROVIDER_URL=
JOBMATCH_DEFAULT_RESUME_PATH=C:\path\to\resume.pdf
JOBMATCH_DB_PATH=data/jobmatch.sqlite3
JOBMATCH_REMOTEOK_URL=https://remoteok.com/api
```

`JOBMATCH_API_KEY` is sent only to `JOBMATCH_PROVIDER_URL` as:

```text
Authorization: Bearer <token>
```

The public RemoteOK adapter never receives the key.

## Custom Job API Contract

Set `JOBMATCH_PROVIDER_URL` to an endpoint that accepts:

- `query`
- `location`
- `remote`
- `limit`

Supported response shapes:

```json
[
  {
    "title": "AI Engineer",
    "company": "Example Labs",
    "location": "Remote",
    "description": "Python, LLM, RAG, Streamlit",
    "url": "https://example.com/apply",
    "tags": ["Python", "RAG"]
  }
]
```

```json
{ "jobs": [ ... ] }
```

```json
{ "data": [ ... ] }
```

## Documentation

The `project_docs` folder contains the professional deep dive:

- [Workflow](project_docs/01_WORKFLOW.md)
- [Tech Stack Deep Dive](project_docs/02_TECHSTACK_DEEP_DIVE.md)
- [Build Intuition](project_docs/03_BUILD_INTUITION.md)
- [Scoring and Matching](project_docs/04_SCORING_AND_MATCHING.md)
- [Deployment and Scaling](project_docs/05_DEPLOYMENT_AND_SCALING.md)
- [Operations and Guardrails](project_docs/06_OPERATIONS_AND_GUARDRAILS.md)

## Verification

```powershell
& "C:\Users\aniskuku\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe" scripts\verify_project.py
& "C:\Users\aniskuku\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe" -m compileall app.py jobmatch scripts
```

Expected:

```text
JobMatch AI verification passed.
```

## Scale Path

- Replace SQLite with Postgres for multi-user deployments.
- Move provider calls into a queue for scheduled search loops.
- Add per-provider rate limits and caching.
- Add user auth and encrypted per-user secrets.
- Add human approval before any future auto-apply workflow.
