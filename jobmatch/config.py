from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


APP_DIR = Path(__file__).resolve().parents[1]


def load_local_env(path: Path | None = None) -> None:
    """Load simple KEY=VALUE lines from a local .env file."""
    env_path = path or APP_DIR / ".env"
    if not env_path.exists():
        return

    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


def get_setting(name: str, default: str = "") -> str:
    return os.getenv(name, default).strip()


def mask_secret(value: str) -> str:
    if not value:
        return "not configured"
    if len(value) <= 8:
        return "configured"
    return f"{value[:2]}...{value[-4:]}"


@dataclass(frozen=True)
class Settings:
    api_key: str
    provider_url: str
    default_resume_path: Path | None
    db_path: Path
    remoteok_url: str

    @property
    def api_key_status(self) -> str:
        return mask_secret(self.api_key)

    @property
    def has_custom_provider(self) -> bool:
        return bool(self.provider_url)


def load_settings() -> Settings:
    load_local_env()
    resume_path_raw = get_setting("JOBMATCH_DEFAULT_RESUME_PATH")
    resume_path = Path(resume_path_raw) if resume_path_raw else None
    db_path = Path(get_setting("JOBMATCH_DB_PATH", "data/jobmatch.sqlite3"))
    if not db_path.is_absolute():
        db_path = APP_DIR / db_path

    return Settings(
        api_key=get_setting("JOBMATCH_API_KEY"),
        provider_url=get_setting("JOBMATCH_PROVIDER_URL"),
        default_resume_path=resume_path,
        db_path=db_path,
        remoteok_url=get_setting("JOBMATCH_REMOTEOK_URL", "https://remoteok.com/api"),
    )
