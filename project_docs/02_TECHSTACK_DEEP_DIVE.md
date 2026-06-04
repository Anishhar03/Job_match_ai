# Tech Stack Deep Dive

## Python

Python is used because the project needs resume parsing, text processing, scoring, provider adapters, SQLite storage, and a quick web UI. Python keeps those pieces simple and readable.

## Streamlit

Streamlit powers the dashboard. It was chosen because:

- it runs locally with one command
- it supports file uploads and forms
- it is easy to deploy on Streamlit Community Cloud
- it works well for AI and data applications

The app uses Streamlit for:

- resume upload
- target role form
- match cards
- tabbed product surfaces
- CSV download
- search history table

## pypdf

`pypdf` extracts text from uploaded PDF resumes. This keeps the project free and local.

The parser is intentionally conservative. It extracts facts, but does not invent missing information.

## requests

`requests` is used for job-provider adapters. The current app includes:

- `RemoteOkProvider`
- `CustomRestProvider`
- local sample fallback

`CustomRestProvider` sends `JOBMATCH_API_KEY` as a Bearer token only to the configured custom API URL.

## SQLite

SQLite stores search runs and matches. It is enough for a single-user local app and keeps setup simple.

The storage layer can later move to Postgres without changing the UI contract because the rest of the app talks to `storage.py`, not raw SQL.

## Module Breakdown

```text
app.py
    Streamlit UI, state, forms, cards, tabs, and CSV export

jobmatch/config.py
    .env loading, settings, secret masking

jobmatch/resume.py
    PDF/text extraction and CandidateProfile parsing

jobmatch/search.py
    job provider adapters, dedupe, fallback source

jobmatch/scoring.py
    matching algorithm and apply-plan generation

jobmatch/storage.py
    SQLite tables, search run persistence, history reads

scripts/verify_project.py
    smoke test for parsing, scoring, and database writes
```

## Trade-Offs

- Streamlit is faster to ship than React plus FastAPI, but a larger multi-user SaaS could split frontend and backend later.
- Regex and dictionaries are transparent for early resume parsing, but an LLM or layout-aware parser can improve extraction later.
- SQLite is ideal for local use, while Postgres is better for teams and cloud scale.
- Public job feeds are useful for demos, but high-quality production job search benefits from paid provider APIs or direct ATS integrations.
