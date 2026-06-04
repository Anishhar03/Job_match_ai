from __future__ import annotations

import re
import tempfile
from pathlib import Path

from pypdf import PdfReader

from .models import CandidateProfile
from .skills import extract_skills


ROLE_WORDS = (
    "engineer",
    "developer",
    "intern",
    "analyst",
    "architect",
    "consultant",
    "scientist",
    "specialist",
    "administrator",
)


def normalize_text(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def extract_pdf_text(path: Path) -> str:
    reader = PdfReader(str(path))
    return "\n".join((page.extract_text() or "") for page in reader.pages)


def extract_uploaded_text(name: str, content: bytes) -> str:
    suffix = Path(name).suffix.lower()
    if suffix == ".pdf":
        with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
            tmp.write(content)
            tmp_path = Path(tmp.name)
        try:
            return extract_pdf_text(tmp_path)
        finally:
            tmp_path.unlink(missing_ok=True)
    return content.decode("utf-8", errors="ignore")


def pick_name(lines: list[str]) -> str:
    for line in lines[:8]:
        clean = line.strip()
        if not clean:
            continue
        if "@" in clean or re.search(r"\d{5,}", clean):
            continue
        if len(clean.split()) <= 5:
            return clean
    return "Candidate"


def extract_contact(text: str) -> tuple[str, str]:
    email_match = re.search(r"[\w.+-]+@[\w-]+\.[\w.-]+", text)
    phone_match = re.search(r"(\+?\d[\d\s().-]{8,}\d)", text)
    email = email_match.group(0) if email_match else ""
    phone = phone_match.group(0).strip() if phone_match else ""
    return email, phone


def extract_years(text: str) -> float:
    explicit = [
        float(match)
        for match in re.findall(r"(\d+(?:\.\d+)?)\+?\s*(?:years|yrs)\b", text, re.I)
    ]
    spans = []
    for start, end in re.findall(
        r"\b(20\d{2}|19\d{2})\b\s*(?:-|to|–)\s*(present|current|20\d{2}|19\d{2})",
        text,
        re.I,
    ):
        start_year = int(start)
        end_year = 2026 if end.lower() in {"present", "current"} else int(end)
        if end_year >= start_year:
            spans.append(min(end_year - start_year, 12))
    return max(explicit + [sum(spans)] + [0.0])


def extract_lines_by_keywords(lines: list[str], keywords: tuple[str, ...], limit: int = 8) -> list[str]:
    values = []
    for line in lines:
        clean = normalize_text(line)
        lowered = clean.lower()
        if clean and any(keyword in lowered for keyword in keywords):
            values.append(clean[:140])
    return list(dict.fromkeys(values))[:limit]


def parse_resume(text: str) -> CandidateProfile:
    raw_lines = [line.strip() for line in text.splitlines() if line.strip()]
    compact_text = "\n".join(raw_lines)
    email, phone = extract_contact(compact_text)
    roles = extract_lines_by_keywords(raw_lines, ROLE_WORDS, limit=8)
    education = extract_lines_by_keywords(
        raw_lines,
        ("university", "college", "bachelor", "master", "degree", "b.tech", "btech"),
        limit=6,
    )
    projects = extract_lines_by_keywords(
        raw_lines,
        ("project", "github", "built", "developed", "implemented", "created"),
        limit=8,
    )
    name = pick_name(raw_lines)
    skills = extract_skills(compact_text)
    headline = roles[0] if roles else ", ".join(skills[:4])

    return CandidateProfile(
        name=name,
        headline=headline,
        email=email,
        phone=phone,
        total_years=extract_years(compact_text),
        skills=skills,
        roles=roles,
        education=education,
        projects=projects,
        raw_text=compact_text,
    )
