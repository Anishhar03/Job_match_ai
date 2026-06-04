from __future__ import annotations

import re
from collections import Counter

from .models import CandidateProfile, JobPosting, MatchResult, SearchPreferences
from .skills import extract_skills


STOPWORDS = {
    "and",
    "the",
    "for",
    "with",
    "that",
    "this",
    "from",
    "you",
    "your",
    "are",
    "will",
    "our",
    "job",
    "role",
    "team",
    "work",
    "using",
    "have",
    "has",
}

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

ROLE_STOPWORDS = QUERY_STOPWORDS | {
    "development",
    "business",
    "project",
    "management",
    "experience",
    "responsible",
    "worked",
    "built",
}

NON_TECH_TITLE_MARKERS = (
    "sales",
    "business development",
    "executive assistant",
    "assistant",
    "customer success",
    "account executive",
    "marketing",
    "recruiter",
    "talent acquisition",
    "finance",
    "operations manager",
)

TECH_TARGET_MARKERS = {
    "ai",
    "ml",
    "python",
    "backend",
    "frontend",
    "fullstack",
    "full-stack",
    "data",
    "rag",
    "llm",
    "django",
    "java",
}


def tokenize(text: str) -> list[str]:
    return [
        token
        for token in re.findall(r"[a-zA-Z][a-zA-Z0-9.+#-]{2,}", text.lower())
        if token not in STOPWORDS
    ]


def query_keywords(preferences: SearchPreferences) -> set[str]:
    raw = " ".join(preferences.query_terms).lower()
    tokens = re.findall(r"[a-z][a-z0-9.+#-]{1,}", raw)
    return {token for token in tokens if token not in QUERY_STOPWORDS}


def title_alignment(profile: CandidateProfile, job: JobPosting, preferences: SearchPreferences) -> int:
    title = job.title.lower()
    query_terms = preferences.query_terms
    if query_terms and any(term in title for term in query_terms):
        return 20
    keywords = query_keywords(preferences)
    title_and_tags = " ".join([job.title, " ".join(job.tags)]).lower()
    if keywords and keywords & set(tokenize(title)):
        return 18
    if keywords and keywords & set(tokenize(title_and_tags)):
        return 14
    if keywords and keywords & set(tokenize(job.searchable_text)):
        return 6
    role_words = {
        word
        for word in tokenize(" ".join(profile.roles + [profile.headline]).lower())
        if word not in ROLE_STOPWORDS
    }
    if role_words and role_words & set(tokenize(title)):
        return 10
    if any(skill.lower() in title for skill in profile.skills):
        return 10
    return 3


def seniority_score(profile: CandidateProfile, job: JobPosting) -> int:
    text = job.searchable_text.lower()
    years = profile.total_years
    if any(word in text for word in ("intern", "entry", "junior", "graduate")):
        return 10 if years <= 3 else 7
    if any(word in text for word in ("senior", "lead", "principal", "staff", "director", "vice president", "vp")):
        return 10 if years >= 5 else 3
    return 8 if years <= 5 else 10


def keyword_overlap(profile: CandidateProfile, job: JobPosting) -> int:
    profile_counts = Counter(tokenize(profile.raw_text))
    job_terms = set(tokenize(job.searchable_text))
    if not job_terms:
        return 0
    overlap = sum(1 for term in job_terms if term in profile_counts)
    return min(15, int((overlap / max(len(job_terms), 1)) * 55))


def location_score(job: JobPosting, preferences: SearchPreferences) -> int:
    if preferences.remote_only and job.remote:
        return 10
    if preferences.location and preferences.location.lower() in job.location.lower():
        return 10
    if "remote" in job.location.lower():
        return 8
    return 5


def skill_score(profile_skills: list[str], job_skills: list[str]) -> tuple[int, list[str], list[str]]:
    profile_set = set(profile_skills)
    job_set = set(job_skills)
    if not job_set:
        return 6, [], []
    matched = sorted(profile_set & job_set)
    missing = sorted(job_set - profile_set)
    score = int((len(matched) / max(len(job_set), 3)) * 45)
    return score, matched, missing[:8]


def role_family_penalty(job: JobPosting, preferences: SearchPreferences) -> int:
    title = job.title.lower()
    targets = query_keywords(preferences)
    if targets & TECH_TARGET_MARKERS and any(marker in title for marker in NON_TECH_TITLE_MARKERS):
        return 25
    return 0


def category_for(score: int) -> str:
    if score >= 82:
        return "Strong match"
    if score >= 68:
        return "Good match"
    if score >= 55:
        return "Worth review"
    return "Low fit"


def build_reasons(
    score_parts: dict[str, int],
    matched: list[str],
    missing: list[str],
    job: JobPosting,
    penalty: int,
) -> list[str]:
    reasons = []
    if matched:
        reasons.append("Direct skill overlap: " + ", ".join(matched[:8]))
    if score_parts["title"] >= 14:
        reasons.append("Role title aligns with the target search or resume history.")
    if score_parts["location"] >= 8:
        reasons.append("Location and remote preference are compatible.")
    if missing:
        reasons.append("Gaps to address: " + ", ".join(missing[:6]))
    if penalty:
        reasons.append("Role-family warning: title appears outside the target engineering track.")
    if job.salary:
        reasons.append(f"Salary signal available: {job.salary}")
    return reasons[:5]


def build_action_plan(profile: CandidateProfile, job: JobPosting, matched: list[str], missing: list[str]) -> list[str]:
    plan = []
    if matched:
        plan.append("Lead the resume summary with " + ", ".join(matched[:4]) + ".")
    if profile.projects:
        plan.append("Attach the most relevant project evidence: " + profile.projects[0][:120])
    if missing:
        plan.append("Before applying, add honest context for: " + ", ".join(missing[:4]) + ".")
    plan.append("Tailor the first cover-letter paragraph to " + job.company + " and the role title.")
    return plan[:4]


def score_job(profile: CandidateProfile, job: JobPosting, preferences: SearchPreferences) -> MatchResult:
    job_skills = extract_skills(job.searchable_text)
    skill_points, matched, missing = skill_score(profile.skills, job_skills)
    parts = {
        "skills": skill_points,
        "title": title_alignment(profile, job, preferences),
        "seniority": seniority_score(profile, job),
        "location": location_score(job, preferences),
        "keywords": keyword_overlap(profile, job),
    }
    penalty = role_family_penalty(job, preferences)
    score = max(0, min(100, sum(parts.values()) - penalty))
    return MatchResult(
        job=job,
        score=score,
        category=category_for(score),
        matched_skills=matched,
        missing_skills=missing,
        reasons=build_reasons(parts, matched, missing, job, penalty),
        action_plan=build_action_plan(profile, job, matched, missing),
        score_parts=parts,
        penalty=penalty,
    )


def rank_jobs(
    profile: CandidateProfile,
    jobs: list[JobPosting],
    preferences: SearchPreferences,
) -> list[MatchResult]:
    ranked = [score_job(profile, job, preferences) for job in jobs]
    ranked.sort(key=lambda result: result.score, reverse=True)
    return [result for result in ranked if result.score >= preferences.min_score]
