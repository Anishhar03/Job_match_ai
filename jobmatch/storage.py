from __future__ import annotations

import json
import sqlite3
from datetime import datetime
from pathlib import Path

from .models import CandidateProfile, MatchResult, SearchPreferences, SearchRun


def connect(db_path: Path) -> sqlite3.Connection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path: Path) -> None:
    with connect(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS search_runs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT NOT NULL,
                query TEXT NOT NULL,
                location TEXT NOT NULL,
                remote_only INTEGER NOT NULL,
                min_score INTEGER NOT NULL,
                candidate_name TEXT NOT NULL,
                candidate_skills TEXT NOT NULL,
                total_jobs INTEGER NOT NULL,
                average_score REAL NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS job_matches (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                run_id INTEGER NOT NULL,
                job_id TEXT NOT NULL,
                title TEXT NOT NULL,
                company TEXT NOT NULL,
                location TEXT NOT NULL,
                source TEXT NOT NULL,
                url TEXT NOT NULL,
                score INTEGER NOT NULL,
                category TEXT NOT NULL,
                matched_skills TEXT NOT NULL,
                missing_skills TEXT NOT NULL,
                reasons TEXT NOT NULL,
                action_plan TEXT NOT NULL,
                FOREIGN KEY(run_id) REFERENCES search_runs(id)
            )
            """
        )


def save_search_run(
    db_path: Path,
    profile: CandidateProfile,
    preferences: SearchPreferences,
    matches: list[MatchResult],
) -> int:
    init_db(db_path)
    average = sum(match.score for match in matches) / len(matches) if matches else 0.0
    with connect(db_path) as conn:
        cursor = conn.execute(
            """
            INSERT INTO search_runs (
                created_at, query, location, remote_only, min_score, candidate_name,
                candidate_skills, total_jobs, average_score
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                datetime.utcnow().isoformat(timespec="seconds"),
                preferences.query,
                preferences.location,
                int(preferences.remote_only),
                preferences.min_score,
                profile.name,
                json.dumps(profile.skills),
                len(matches),
                average,
            ),
        )
        run_id = int(cursor.lastrowid)
        for match in matches:
            conn.execute(
                """
                INSERT INTO job_matches (
                    run_id, job_id, title, company, location, source, url, score,
                    category, matched_skills, missing_skills, reasons, action_plan
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    run_id,
                    match.job.job_id,
                    match.job.title,
                    match.job.company,
                    match.job.location,
                    match.job.source,
                    match.job.url,
                    match.score,
                    match.category,
                    json.dumps(match.matched_skills),
                    json.dumps(match.missing_skills),
                    json.dumps(match.reasons),
                    json.dumps(match.action_plan),
                ),
            )
    return run_id


def recent_runs(db_path: Path, limit: int = 8) -> list[SearchRun]:
    init_db(db_path)
    with connect(db_path) as conn:
        rows = conn.execute(
            """
            SELECT id, created_at, query, location, total_jobs, average_score
            FROM search_runs
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
    return [
        SearchRun(
            run_id=int(row["id"]),
            created_at=datetime.fromisoformat(row["created_at"]),
            query=str(row["query"]),
            location=str(row["location"]),
            total_jobs=int(row["total_jobs"]),
            average_score=float(row["average_score"]),
        )
        for row in rows
    ]
