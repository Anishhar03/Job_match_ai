from __future__ import annotations

from pathlib import Path
import sys
import os


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from jobmatch.models import SearchPreferences
from jobmatch.resume import parse_resume
from jobmatch.scoring import rank_jobs
from jobmatch.search import SAMPLE_JOBS
from jobmatch.storage import init_db, recent_runs, save_search_run


SAMPLE_RESUME = """
Anish Kumar
Software Development Engineer and AI Engineer
Python, Django, Streamlit, LangChain, RAG, REST API, SQL, Docker, GitHub
Built AI assistants with retrieval augmented generation and production dashboards.
Developed backend services, automation workflows, and security projects.
B.Tech Computer Science
"""


def main() -> None:
    profile = parse_resume(SAMPLE_RESUME)
    assert profile.name == "Anish Kumar"
    assert "Python" in profile.skills
    preferences = SearchPreferences(query="AI Engineer, Python Developer", location="Remote", min_score=40)
    matches = rank_jobs(profile, SAMPLE_JOBS, preferences)
    assert matches, "Expected at least one ranked sample job"
    assert matches[0].score >= matches[-1].score

    db_path = PROJECT_ROOT / "data" / f"verify-{os.getpid()}.sqlite3"
    init_db(db_path)
    run_id = save_search_run(db_path, profile, preferences, matches)
    assert run_id > 0
    runs = recent_runs(db_path)
    assert runs and runs[0].total_jobs == len(matches)

    print("JobMatch AI verification passed.")


if __name__ == "__main__":
    main()
