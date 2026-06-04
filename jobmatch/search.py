from __future__ import annotations

import hashlib
import re
from typing import Iterable

import requests

from .config import Settings
from .models import JobPosting, SearchPreferences


SAMPLE_JOBS = [
    JobPosting(
        job_id="sample-ai-engineer",
        title="AI Engineer - RAG Applications",
        company="Nimbus Labs",
        location="Remote",
        remote=True,
        url="https://example.com/jobs/ai-engineer-rag",
        description=(
            "Build Python and LangChain based RAG systems, integrate LLM APIs, "
            "ship Streamlit prototypes, design evaluation workflows, and deploy "
            "production-ready AI features."
        ),
        tags=["Python", "LangChain", "RAG", "LLM", "Streamlit"],
        source="sample",
        salary="$90k-$130k",
    ),
    JobPosting(
        job_id="sample-python-backend",
        title="Software Development Engineer - Python Backend",
        company="OrbitScale",
        location="Bengaluru / Remote",
        remote=True,
        url="https://example.com/jobs/python-backend-sde",
        description=(
            "Own backend services using Python, Django, REST APIs, SQL, Docker, "
            "CI/CD, and cloud deployment. Collaborate with product and data teams."
        ),
        tags=["Python", "Django", "REST API", "SQL", "Docker"],
        source="sample",
        salary="Competitive",
    ),
    JobPosting(
        job_id="sample-mlops",
        title="Junior MLOps Engineer",
        company="ModelWorks",
        location="Remote",
        remote=True,
        url="https://example.com/jobs/junior-mlops",
        description=(
            "Support ML model deployment, monitoring, Python automation, Docker, "
            "Linux, GitHub Actions, and data pipelines for NLP models."
        ),
        tags=["Python", "MLOps", "Docker", "Linux", "NLP"],
        source="sample",
        salary="$60k-$95k",
    ),
    JobPosting(
        job_id="sample-java-security",
        title="Java Security Engineer",
        company="SecureStack",
        location="Pune",
        remote=False,
        url="https://example.com/jobs/java-security",
        description=(
            "Develop Java and Spring Boot services for network security products. "
            "Work with packet analysis, Linux systems, REST APIs, and SQL stores."
        ),
        tags=["Java", "Spring Boot", "Security", "Networking", "SQL"],
        source="sample",
        salary="Competitive",
    ),
]

QUERY_STOPWORDS = {
    "engineer",
    "developer",
    "software",
    "senior",
    "junior",
    "remote",
    "role",
    "job",
    "jobs",
}
WEAK_QUERY_KEYWORDS = {"ai"}


def stable_id(*parts: str) -> str:
    digest = hashlib.sha1("||".join(parts).encode("utf-8", errors="ignore")).hexdigest()
    return digest[:16]


def clean_html(value: str) -> str:
    return re.sub(r"<[^>]+>", " ", value or "").strip()


def meaningful_query_keywords(terms: list[str]) -> set[str]:
    raw = " ".join(terms).lower()
    tokens = re.findall(r"[a-z][a-z0-9.+#-]{1,}", raw)
    return {token for token in tokens if token not in QUERY_STOPWORDS}


def query_matches(haystack: str, terms: list[str], priority_haystack: str = "") -> bool:
    if not terms:
        return True
    if any(term in haystack for term in terms):
        return True
    keywords = meaningful_query_keywords(terms)
    if not keywords:
        return False
    priority_tokens = set(re.findall(r"[a-z][a-z0-9.+#-]{1,}", priority_haystack))
    if keywords & priority_tokens:
        return True
    haystack_tokens = set(re.findall(r"[a-z][a-z0-9.+#-]{1,}", haystack))
    hits = keywords & haystack_tokens
    strong_hits = hits - WEAK_QUERY_KEYWORDS
    return bool(strong_hits) or len(hits) >= 2


class RemoteOkProvider:
    name = "RemoteOK"

    def __init__(self, url: str) -> None:
        self.url = url

    def search(self, preferences: SearchPreferences) -> list[JobPosting]:
        response = requests.get(
            self.url,
            headers={"User-Agent": "JobMatchAI/0.1 (+local job search assistant)"},
            timeout=14,
        )
        response.raise_for_status()
        payload = response.json()
        if not isinstance(payload, list):
            return []

        jobs = []
        terms = preferences.query_terms
        for item in payload:
            if not isinstance(item, dict) or "position" not in item:
                continue
            title = str(item.get("position") or "")
            company = str(item.get("company") or "")
            description = clean_html(str(item.get("description") or ""))
            tags = [str(tag) for tag in item.get("tags", []) if tag]
            location = str(item.get("location") or "Remote")
            haystack = " ".join([title, company, description, " ".join(tags)]).lower()
            priority_haystack = " ".join([title, " ".join(tags)]).lower()
            if not query_matches(haystack, terms, priority_haystack):
                continue
            if preferences.remote_only and "remote" not in location.lower():
                location = "Remote"
            url = str(item.get("url") or item.get("apply_url") or "")
            jobs.append(
                JobPosting(
                    job_id=str(item.get("id") or stable_id(title, company, url)),
                    title=title,
                    company=company,
                    location=location,
                    remote=True,
                    url=url,
                    description=description[:5000],
                    tags=tags,
                    source=self.name,
                    posted_at=str(item.get("date") or ""),
                    salary=str(item.get("salary") or ""),
                )
            )
            if len(jobs) >= preferences.max_results:
                break
        return jobs


class CustomRestProvider:
    name = "Custom API"

    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def search(self, preferences: SearchPreferences) -> list[JobPosting]:
        if not self.settings.provider_url:
            return []
        headers = {"Accept": "application/json", "User-Agent": "JobMatchAI/0.1"}
        if self.settings.api_key:
            headers["Authorization"] = f"Bearer {self.settings.api_key}"

        response = requests.get(
            self.settings.provider_url,
            params={
                "query": preferences.query,
                "location": preferences.location,
                "remote": str(preferences.remote_only).lower(),
                "limit": preferences.max_results,
            },
            headers=headers,
            timeout=18,
        )
        response.raise_for_status()
        payload = response.json()
        items = payload.get("jobs", payload.get("data", payload)) if isinstance(payload, dict) else payload
        if not isinstance(items, list):
            return []
        return [self._parse_item(item) for item in items[: preferences.max_results] if isinstance(item, dict)]

    def _parse_item(self, item: dict) -> JobPosting:
        title = str(item.get("title") or item.get("position") or item.get("job_title") or "Untitled role")
        company = str(item.get("company") or item.get("company_name") or "Unknown company")
        url = str(item.get("url") or item.get("apply_url") or item.get("job_url") or "")
        description = clean_html(str(item.get("description") or item.get("summary") or ""))
        tags = item.get("tags") or item.get("skills") or []
        if isinstance(tags, str):
            tags = [tag.strip() for tag in tags.split(",") if tag.strip()]
        return JobPosting(
            job_id=str(item.get("id") or stable_id(title, company, url)),
            title=title,
            company=company,
            location=str(item.get("location") or "Not specified"),
            remote=bool(item.get("remote", "remote" in description.lower())),
            url=url,
            description=description,
            tags=[str(tag) for tag in tags],
            source=self.name,
            posted_at=str(item.get("posted_at") or item.get("date") or ""),
            salary=str(item.get("salary") or item.get("salary_range") or ""),
        )


def dedupe_jobs(jobs: Iterable[JobPosting]) -> list[JobPosting]:
    seen = set()
    unique = []
    for job in jobs:
        key = (job.url or f"{job.title}:{job.company}").lower()
        if key in seen:
            continue
        seen.add(key)
        unique.append(job)
    return unique


def search_jobs(settings: Settings, preferences: SearchPreferences) -> tuple[list[JobPosting], list[str]]:
    providers = []
    if settings.has_custom_provider:
        providers.append(CustomRestProvider(settings))
    providers.append(RemoteOkProvider(settings.remoteok_url))

    all_jobs: list[JobPosting] = []
    notices: list[str] = []
    for provider in providers:
        try:
            found = provider.search(preferences)
            all_jobs.extend(found)
            notices.append(f"{provider.name}: {len(found)} jobs")
        except Exception as exc:
            notices.append(f"{provider.name}: unavailable ({exc.__class__.__name__})")

    if not all_jobs:
        all_jobs = SAMPLE_JOBS.copy()
        notices.append("Sample fallback: 4 jobs")

    excluded = {company.lower() for company in preferences.excluded_companies}
    filtered = [
        job
        for job in dedupe_jobs(all_jobs)
        if job.company.lower() not in excluded
    ]
    return filtered[: preferences.max_results], notices
