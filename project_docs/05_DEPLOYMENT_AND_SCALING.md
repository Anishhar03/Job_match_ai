# Deployment and Scaling

## Local Run

```powershell
cd "C:\Users\aniskuku\Downloads\leokb test\jobmatch-ai"
python -m streamlit run app.py --server.port 8502
```

## Streamlit Community Cloud

Use this deploy entrypoint after the repo is pushed:

```text
https://share.streamlit.io/deploy?repository=https://github.com/Anishhar03/Job_match_ai&branch=main&mainModule=app.py
```

Recommended secrets:

```toml
JOBMATCH_API_KEY = "your_provider_api_key_here"
JOBMATCH_PROVIDER_URL = "https://your-job-api.example.com/search"
JOBMATCH_DB_PATH = "data/jobmatch.sqlite3"
JOBMATCH_REMOTEOK_URL = "https://remoteok.com/api"
```

Do not set `JOBMATCH_DEFAULT_RESUME_PATH` in cloud unless the file exists in the deployment. Users should upload resumes in the UI.

## Render

The repo includes `render.yaml`.

Deploy URL:

```text
https://render.com/deploy?repo=https://github.com/Anishhar03/Job_match_ai
```

## Docker

```bash
docker build -t jobmatch-ai .
docker run --rm -p 8501:8501 jobmatch-ai
```

## Scaling Path

1. Replace SQLite with Postgres.
2. Put provider searches behind a task queue.
3. Cache provider responses by query and location.
4. Add per-provider rate limits.
5. Add user accounts and encrypted per-user secrets.
6. Add a review queue before auto-apply.
7. Add a feedback loop from saved/rejected/applied jobs.

## Production Concerns

- Public providers may timeout or rate-limit requests.
- Job descriptions are noisy and must be filtered.
- Resume parsing should become layout-aware for complex resumes.
- Multi-user deployment requires auth and encrypted secret storage.
