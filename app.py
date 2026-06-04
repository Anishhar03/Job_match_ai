from __future__ import annotations

import csv
import html
import io
from pathlib import Path

import streamlit as st

from jobmatch.config import load_settings
from jobmatch.models import CandidateProfile, SearchPreferences
from jobmatch.resume import extract_pdf_text, extract_uploaded_text, parse_resume
from jobmatch.scoring import rank_jobs
from jobmatch.search import search_jobs
from jobmatch.storage import init_db, recent_runs, save_search_run


REPOSITORY_URL = "https://github.com/Anishhar03/Job_match_ai"
STREAMLIT_DEPLOY_URL = (
    "https://share.streamlit.io/deploy"
    "?repository=https://github.com/Anishhar03/Job_match_ai"
    "&branch=main&mainModule=app.py"
)


st.set_page_config(
    page_title="JobMatch AI",
    page_icon="JM",
    layout="wide",
    initial_sidebar_state="expanded",
)


def apply_theme() -> None:
    st.markdown(
        """
        <style>
        :root {
            --surface: #ffffff;
            --surface-alt: #f5f7fb;
            --ink: #17202a;
            --muted: #5c6773;
            --line: #d8dee8;
            --teal: #0f766e;
            --blue: #2563eb;
            --amber: #b45309;
            --rose: #be123c;
        }

        .stApp {
            background:
                radial-gradient(circle at 12% 8%, rgba(15, 118, 110, 0.08), transparent 28%),
                radial-gradient(circle at 88% 0%, rgba(37, 99, 235, 0.08), transparent 25%),
                linear-gradient(180deg, #f8fafc 0%, #eef2f7 100%);
            color: var(--ink);
        }

        [data-testid="stSidebar"] {
            background: #ffffff;
            border-right: 1px solid var(--line);
        }

        .block-container {
            max-width: 1240px;
            padding-top: 1.4rem;
            padding-bottom: 3rem;
        }

        .app-header {
            display: grid;
            grid-template-columns: minmax(0, 1fr) auto;
            align-items: center;
            gap: 1rem;
            border-bottom: 1px solid var(--line);
            padding-bottom: 1rem;
            margin-bottom: 1rem;
        }

        .app-title {
            font-size: 2.2rem;
            line-height: 1;
            font-weight: 800;
            color: var(--ink);
            margin: 0;
            letter-spacing: 0;
        }

        .app-subtitle {
            color: var(--muted);
            margin-top: 0.4rem;
            font-size: 0.98rem;
        }

        .status-pill {
            display: inline-flex;
            align-items: center;
            border: 1px solid var(--line);
            border-radius: 999px;
            padding: 0.38rem 0.7rem;
            background: var(--surface);
            color: var(--muted);
            font-size: 0.85rem;
            font-weight: 700;
            white-space: nowrap;
        }

        .header-actions {
            display: flex;
            gap: 0.5rem;
            flex-wrap: wrap;
            justify-content: flex-end;
        }

        .link-button {
            display: inline-flex;
            align-items: center;
            justify-content: center;
            border-radius: 8px;
            padding: 0.48rem 0.72rem;
            border: 1px solid var(--line);
            background: #ffffff;
            color: var(--ink) !important;
            text-decoration: none !important;
            font-size: 0.84rem;
            font-weight: 800;
            white-space: nowrap;
        }

        .link-button.primary {
            background: #0f766e;
            border-color: #0f766e;
            color: #ffffff !important;
        }

        .metric-grid {
            display: grid;
            grid-template-columns: repeat(4, minmax(0, 1fr));
            gap: 0.75rem;
            margin: 0.75rem 0 1rem;
        }

        .metric {
            border: 1px solid var(--line);
            background: var(--surface);
            border-radius: 8px;
            padding: 0.9rem;
        }

        .metric strong {
            display: block;
            font-size: 1.35rem;
            color: var(--ink);
        }

        .metric span {
            color: var(--muted);
            font-size: 0.86rem;
        }

        .profile-panel {
            border: 1px solid var(--line);
            background: rgba(255, 255, 255, 0.88);
            border-radius: 8px;
            padding: 0.9rem;
            margin-bottom: 1rem;
        }

        .job-card {
            border: 1px solid var(--line);
            background: var(--surface);
            border-radius: 8px;
            padding: 1.05rem;
            margin-bottom: 0.8rem;
            box-shadow: 0 8px 20px rgba(23, 32, 42, 0.04);
        }

        .job-card h3 {
            font-size: 1.05rem;
            margin: 0;
            color: var(--ink);
        }

        .job-meta {
            color: var(--muted);
            margin: 0.25rem 0 0.7rem;
            font-size: 0.9rem;
        }

        .score {
            font-size: 1.7rem;
            font-weight: 800;
            color: var(--teal);
            text-align: right;
        }

        .score strong {
            display: block;
            line-height: 1;
        }

        .score span {
            color: var(--muted);
            font-size: 0.72rem;
            font-weight: 800;
            text-transform: uppercase;
        }

        .score-bar {
            width: 100%;
            height: 8px;
            overflow: hidden;
            border-radius: 999px;
            background: #e2e8f0;
            margin-top: 0.65rem;
        }

        .score-fill {
            height: 100%;
            border-radius: 999px;
            background: linear-gradient(90deg, #0f766e, #2563eb);
        }

        .breakdown-grid {
            display: grid;
            grid-template-columns: repeat(5, minmax(0, 1fr));
            gap: 0.45rem;
            margin-top: 0.75rem;
        }

        .breakdown {
            border: 1px solid #e2e8f0;
            background: #f8fafc;
            border-radius: 8px;
            padding: 0.48rem;
        }

        .breakdown strong {
            display: block;
            font-size: 0.95rem;
            color: var(--ink);
        }

        .breakdown span {
            color: var(--muted);
            font-size: 0.72rem;
            font-weight: 700;
            text-transform: uppercase;
        }

        .tag {
            display: inline-block;
            border: 1px solid #cbd5e1;
            color: #334155;
            background: #f8fafc;
            border-radius: 999px;
            padding: 0.2rem 0.48rem;
            margin: 0 0.25rem 0.25rem 0;
            font-size: 0.78rem;
            font-weight: 700;
        }

        .gap-tag {
            border-color: #fcd34d;
            background: #fffbeb;
            color: #92400e;
        }

        .source-tag {
            border-color: #bfdbfe;
            background: #eff6ff;
            color: #1d4ed8;
        }

        .notice-strip {
            display: flex;
            gap: 0.5rem;
            flex-wrap: wrap;
            margin: 0.5rem 0 0.75rem;
        }

        .notice-pill {
            display: inline-flex;
            border: 1px solid #cbd5e1;
            background: #ffffff;
            color: #475569;
            border-radius: 999px;
            padding: 0.28rem 0.6rem;
            font-size: 0.8rem;
            font-weight: 700;
        }

        .pipeline-grid {
            display: grid;
            grid-template-columns: repeat(5, minmax(0, 1fr));
            gap: 0.7rem;
            margin-top: 0.7rem;
        }

        .pipeline-step {
            border: 1px solid var(--line);
            background: #ffffff;
            border-radius: 8px;
            padding: 0.85rem;
            min-height: 112px;
        }

        .pipeline-step strong {
            display: block;
            color: var(--ink);
            margin-bottom: 0.35rem;
        }

        .small-muted {
            color: var(--muted);
            font-size: 0.88rem;
        }

        .stButton > button,
        .stDownloadButton > button,
        [data-testid="stFormSubmitButton"] button {
            border-radius: 8px;
            border: 1px solid #0f766e;
            background: #0f766e;
            color: white;
            font-weight: 800;
        }

        .stTextInput input,
        .stTextArea textarea,
        .stNumberInput input,
        .stSelectbox div[data-baseweb="select"] {
            border-radius: 8px;
        }

        @media (max-width: 860px) {
            .app-header {
                display: block;
            }
            .metric-grid {
                grid-template-columns: repeat(2, minmax(0, 1fr));
            }
            .breakdown-grid,
            .pipeline-grid {
                grid-template-columns: repeat(2, minmax(0, 1fr));
            }
            .score {
                text-align: left;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def tag_list(values: list[str], class_name: str = "tag") -> str:
    return "".join(
        f'<span class="{class_name}">{html.escape(value)}</span>' for value in values
    )


def provider_notice_list(values: list[str]) -> str:
    return "".join(
        f'<span class="notice-pill">{html.escape(value)}</span>' for value in values
    )


def matches_to_csv(matches) -> str:
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(
        [
            "score",
            "category",
            "title",
            "company",
            "location",
            "source",
            "url",
            "matched_skills",
            "missing_skills",
            "reasons",
            "action_plan",
        ]
    )
    for match in matches:
        writer.writerow(
            [
                match.score,
                match.category,
                match.job.title,
                match.job.company,
                match.job.location,
                match.job.source,
                match.job.url,
                ", ".join(match.matched_skills),
                ", ".join(match.missing_skills),
                " | ".join(match.reasons),
                " | ".join(match.action_plan),
            ]
        )
    return output.getvalue()


def load_resume_from_path(path: Path) -> CandidateProfile:
    if path.suffix.lower() == ".pdf":
        text = extract_pdf_text(path)
    else:
        text = path.read_text(encoding="utf-8", errors="ignore")
    return parse_resume(text)


def set_profile(profile: CandidateProfile, source: str) -> None:
    st.session_state.profile = profile
    st.session_state.resume_source = source


def ensure_default_profile(settings) -> None:
    if "profile" in st.session_state:
        return
    path = settings.default_resume_path
    if path and path.exists():
        try:
            set_profile(load_resume_from_path(path), f"Default resume: {path.name}")
        except Exception as exc:
            st.session_state.resume_error = f"Could not read default resume: {exc}"


def render_header(settings) -> None:
    key_label = "API key " + ("loaded" if settings.api_key else "not set")
    provider_label = "custom provider ready" if settings.has_custom_provider else "RemoteOK plus local fallback"
    st.markdown(
        f"""
        <div class="app-header">
            <div>
                <h1 class="app-title">JobMatch AI</h1>
                <div class="app-subtitle">Resume-aware job discovery, ranking, and apply planning.</div>
            </div>
            <div class="header-actions">
                <span class="status-pill">{html.escape(key_label)}</span>
                <span class="status-pill">{html.escape(provider_label)}</span>
                <a class="link-button" href="{REPOSITORY_URL}" target="_blank">GitHub</a>
                <a class="link-button primary" href="{STREAMLIT_DEPLOY_URL}" target="_blank">Deploy</a>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_profile_summary(profile: CandidateProfile) -> None:
    skills_count = len(profile.skills)
    roles_count = len(profile.roles)
    projects_count = len(profile.projects)
    st.markdown(
        f"""
        <div class="metric-grid">
            <div class="metric"><strong>{html.escape(profile.name)}</strong><span>Candidate</span></div>
            <div class="metric"><strong>{skills_count}</strong><span>Detected skills</span></div>
            <div class="metric"><strong>{profile.total_years:g}</strong><span>Estimated years</span></div>
            <div class="metric"><strong>{roles_count + projects_count}</strong><span>Role and project signals</span></div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if profile.headline:
        st.markdown(
            f'<div class="profile-panel"><strong>{html.escape(profile.headline)}</strong></div>',
            unsafe_allow_html=True,
        )
    if profile.skills:
        st.markdown(tag_list(profile.skills[:28]), unsafe_allow_html=True)


def breakdown_cells(match) -> str:
    labels = {
        "skills": "Skills",
        "title": "Title",
        "seniority": "Level",
        "location": "Location",
        "keywords": "Signal",
    }
    cells = []
    for key, label in labels.items():
        value = match.score_parts.get(key, 0)
        cells.append(
            f'<div class="breakdown"><strong>{value}</strong><span>{label}</span></div>'
        )
    return "".join(cells)


def render_job_card(match) -> None:
    job = match.job
    url = html.escape(job.url or "#")
    source = html.escape(job.source)
    tags = tag_list(match.matched_skills[:10])
    missing = tag_list(match.missing_skills[:8], "tag gap-tag")
    reasons = "".join(f"<li>{html.escape(reason)}</li>" for reason in match.reasons)
    actions = "".join(f"<li>{html.escape(action)}</li>" for action in match.action_plan)
    score_width = max(0, min(100, match.score))
    breakdown = breakdown_cells(match)
    st.markdown(
        f"""
        <div class="job-card">
            <div style="display:grid;grid-template-columns:minmax(0,1fr) 90px;gap:1rem;">
                <div>
                    <h3>{html.escape(job.title)}</h3>
                    <div class="job-meta">{html.escape(job.company)} | {html.escape(job.location)} | <span class="tag source-tag">{source}</span></div>
                </div>
                <div class="score"><strong>{match.score}</strong><span>fit</span></div>
            </div>
            <div class="score-bar"><div class="score-fill" style="width:{score_width}%;"></div></div>
            <div class="small-muted"><strong>{html.escape(match.category)}</strong></div>
            <div class="breakdown-grid">{breakdown}</div>
            <div style="margin-top:0.65rem;">{tags or '<span class="small-muted">No direct skill tags detected.</span>'}</div>
            <div style="margin-top:0.4rem;">{missing}</div>
            <div style="display:grid;grid-template-columns:1fr 1fr;gap:1rem;margin-top:0.7rem;">
                <div><strong>Why it matches</strong><ul>{reasons}</ul></div>
                <div><strong>Apply plan</strong><ul>{actions}</ul></div>
            </div>
            <div style="margin-top:0.5rem;"><a href="{url}" target="_blank">Open job</a></div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_sidebar(settings) -> None:
    st.sidebar.header("Resume")
    uploaded = st.sidebar.file_uploader("PDF or text resume", type=["pdf", "txt", "md"])
    if uploaded is not None:
        try:
            content = uploaded.getvalue()
            profile = parse_resume(extract_uploaded_text(uploaded.name, content))
            set_profile(profile, f"Uploaded: {uploaded.name}")
            st.sidebar.success("Resume analyzed.")
        except Exception as exc:
            st.sidebar.error(f"Could not parse resume: {exc}")

    if settings.default_resume_path and settings.default_resume_path.exists():
        if st.sidebar.button("Reload default resume", use_container_width=True):
            set_profile(
                load_resume_from_path(settings.default_resume_path),
                f"Default resume: {settings.default_resume_path.name}",
            )

    st.sidebar.header("System")
    st.sidebar.write(f"API key: `{settings.api_key_status}`")
    st.sidebar.write(f"Database: `{settings.db_path.name}`")
    st.sidebar.write("Provider: `RemoteOK`")
    if settings.has_custom_provider:
        st.sidebar.write("Custom API: `enabled`")
    else:
        st.sidebar.write("Custom API: `not configured`")


def render_search(settings, profile: CandidateProfile) -> None:
    with st.form("job-search-form"):
        left, mid, right = st.columns([2.2, 1.4, 1])
        with left:
            query = st.text_input(
                "Target roles",
                value="AI Engineer, Python Developer, Software Engineer",
            )
        with mid:
            location = st.text_input("Location", value="Remote")
        with right:
            min_score = st.number_input("Minimum score", min_value=0, max_value=100, value=55, step=5)

        col_a, col_b, col_c = st.columns([1, 1, 2])
        with col_a:
            remote_only = st.checkbox("Remote first", value=True)
        with col_b:
            max_results = st.number_input("Max jobs", min_value=5, max_value=100, value=40, step=5)
        with col_c:
            excluded = st.text_input("Exclude companies", value="")

        submitted = st.form_submit_button("Search and rank jobs", use_container_width=True)

    if not submitted:
        return

    preferences = SearchPreferences(
        query=query,
        location=location,
        remote_only=remote_only,
        min_score=int(min_score),
        max_results=int(max_results),
        excluded_companies=[item.strip() for item in excluded.split(",") if item.strip()],
    )
    with st.spinner("Searching job sources and scoring matches..."):
        jobs, notices = search_jobs(settings, preferences)
        matches = rank_jobs(profile, jobs, preferences)
        run_id = save_search_run(settings.db_path, profile, preferences, matches)

    st.session_state.matches = matches
    st.session_state.provider_notices = notices
    st.session_state.run_id = run_id


def render_matches() -> None:
    matches = st.session_state.get("matches", [])
    notices = st.session_state.get("provider_notices", [])
    if notices:
        st.markdown(
            f'<div class="notice-strip">{provider_notice_list(notices)}</div>',
            unsafe_allow_html=True,
        )
    if "run_id" in st.session_state:
        st.caption(f"Saved search run #{st.session_state.run_id}")
    if not matches:
        st.info("No ranked jobs yet. Run a search after loading a resume.")
        return
    top_score = matches[0].score
    average = sum(match.score for match in matches) / len(matches)
    strong = sum(1 for match in matches if match.score >= 82)
    st.markdown(
        f"""
        <div class="metric-grid">
            <div class="metric"><strong>{len(matches)}</strong><span>Ranked jobs</span></div>
            <div class="metric"><strong>{top_score}</strong><span>Top score</span></div>
            <div class="metric"><strong>{average:.1f}</strong><span>Average score</span></div>
            <div class="metric"><strong>{strong}</strong><span>Strong matches</span></div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.download_button(
        "Download ranked matches CSV",
        data=matches_to_csv(matches),
        file_name="jobmatch-ranked-results.csv",
        mime="text/csv",
        use_container_width=True,
    )
    for match in matches:
        render_job_card(match)


def render_resume_intelligence(profile: CandidateProfile) -> None:
    left, right = st.columns(2)
    with left:
        st.subheader("Role Evidence")
        if profile.roles:
            for role in profile.roles:
                st.write(f"- {role}")
        else:
            st.write("No role lines detected.")
        st.subheader("Projects")
        if profile.projects:
            for project in profile.projects:
                st.write(f"- {project}")
        else:
            st.write("No project lines detected.")
    with right:
        st.subheader("Education")
        if profile.education:
            for item in profile.education:
                st.write(f"- {item}")
        else:
            st.write("No education lines detected.")
        st.subheader("Contact")
        st.write(profile.email or "Email not detected.")
        st.write(profile.phone or "Phone not detected.")


def render_history(settings) -> None:
    runs = recent_runs(settings.db_path)
    if not runs:
        st.info("No saved searches yet.")
        return
    st.dataframe(
        [
            {
                "Run": run.run_id,
                "Created": run.created_at.strftime("%Y-%m-%d %H:%M"),
                "Query": run.query,
                "Location": run.location,
                "Jobs": run.total_jobs,
                "Avg score": round(run.average_score, 1),
            }
            for run in runs
        ],
        use_container_width=True,
        hide_index=True,
    )


def render_architecture() -> None:
    st.subheader("Production Shape")
    st.write(
        "Resume parsing, job normalization, scoring, provider adapters, and storage are split into separate modules."
    )
    st.code(
        """
jobmatch/
  config.py     local secrets and provider settings
  resume.py     PDF/text parsing and profile extraction
  search.py     RemoteOK, custom API, and fallback provider adapters
  scoring.py    match ranking, gap detection, and apply planning
  storage.py    SQLite search history
app.py          Streamlit product dashboard
        """.strip(),
        language="text",
    )
    st.subheader("Provider Contract")
    st.write(
        "Set JOBMATCH_PROVIDER_URL to any JSON job endpoint. The app sends JOBMATCH_API_KEY as a Bearer token and expects a list, data list, or jobs list."
    )
    st.subheader("Workflow")
    st.markdown(
        """
        <div class="pipeline-grid">
            <div class="pipeline-step"><strong>1. Parse</strong><span class="small-muted">Extract resume facts from PDF or text.</span></div>
            <div class="pipeline-step"><strong>2. Normalize</strong><span class="small-muted">Convert jobs into one stable schema.</span></div>
            <div class="pipeline-step"><strong>3. Score</strong><span class="small-muted">Compare skills, title, level, location, and keywords.</span></div>
            <div class="pipeline-step"><strong>4. Explain</strong><span class="small-muted">Show match reasons, gaps, and apply actions.</span></div>
            <div class="pipeline-step"><strong>5. Persist</strong><span class="small-muted">Save search runs and match history in SQLite.</span></div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def main() -> None:
    apply_theme()
    settings = load_settings()
    init_db(settings.db_path)
    ensure_default_profile(settings)
    render_sidebar(settings)
    render_header(settings)

    profile = st.session_state.get("profile")
    if "resume_error" in st.session_state:
        st.warning(st.session_state.resume_error)

    if not profile:
        st.info("Load a resume from the sidebar to start matching jobs.")
        return

    st.caption(st.session_state.get("resume_source", "Resume loaded"))
    render_profile_summary(profile)
    tab_search, tab_resume, tab_history, tab_architecture = st.tabs(
        ["Match Board", "Resume Intelligence", "Search History", "Architecture"]
    )
    with tab_search:
        render_search(settings, profile)
        render_matches()
    with tab_resume:
        render_resume_intelligence(profile)
    with tab_history:
        render_history(settings)
    with tab_architecture:
        render_architecture()


if __name__ == "__main__":
    main()
