from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class CandidateProfile:
    name: str = "Candidate"
    headline: str = ""
    email: str = ""
    phone: str = ""
    location: str = ""
    total_years: float = 0.0
    skills: list[str] = field(default_factory=list)
    roles: list[str] = field(default_factory=list)
    companies: list[str] = field(default_factory=list)
    education: list[str] = field(default_factory=list)
    projects: list[str] = field(default_factory=list)
    raw_text: str = ""


@dataclass
class SearchPreferences:
    query: str
    location: str = "Remote"
    remote_only: bool = True
    min_score: int = 55
    max_results: int = 40
    excluded_companies: list[str] = field(default_factory=list)

    @property
    def query_terms(self) -> list[str]:
        return [item.strip().lower() for item in self.query.split(",") if item.strip()]


@dataclass
class JobPosting:
    job_id: str
    title: str
    company: str
    location: str
    remote: bool
    url: str
    description: str
    tags: list[str] = field(default_factory=list)
    source: str = "sample"
    posted_at: str = ""
    salary: str = ""

    @property
    def searchable_text(self) -> str:
        return " ".join(
            [
                self.title,
                self.company,
                self.location,
                self.description,
                " ".join(self.tags),
            ]
        )


@dataclass
class MatchResult:
    job: JobPosting
    score: int
    category: str
    matched_skills: list[str]
    missing_skills: list[str]
    reasons: list[str]
    action_plan: list[str]
    score_parts: dict[str, int] = field(default_factory=dict)
    penalty: int = 0


@dataclass
class SearchRun:
    run_id: int
    created_at: datetime
    query: str
    location: str
    total_jobs: int
    average_score: float
