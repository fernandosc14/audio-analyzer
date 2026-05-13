import os
from pathlib import Path
from typing import List, Optional

try:
    from pydantic_settings import BaseSettings
except Exception:
    try:
        from pydantic import BaseSettings
    except Exception:
        BaseSettings = None  # type: ignore


def _dotenv_value(name: str) -> Optional[str]:
    env_value = os.environ.get(name)
    if env_value:
        return env_value

    env_path = Path(__file__).resolve().parents[2] / ".env"
    if not env_path.exists():
        return None

    for line in env_path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            continue
        key, value = stripped.split("=", 1)
        if key.strip() == name:
            return value.strip().strip('"').strip("'") or None
    return None


def _csv_values(value: Optional[str]) -> List[str]:
    if not value:
        return []
    return [item.strip() for item in value.split(",") if item.strip()]


if BaseSettings:
    class Settings(BaseSettings):
        cors_allow_origins: str = "http://localhost:3000,http://localhost:5173,http://localhost:4173"
        cors_allow_origin_regex: Optional[str] = r"https://.*\.vercel\.app"
        tmp_dir: str = "tmp_uploads"
        tmp_file_ttl_hours: int = 24
        max_upload_mb: int = 10
        analysis_mode: str = "full"
        max_analysis_duration_seconds: int = 60
        analysis_sample_rate: int = 22050
        groq_api_key: Optional[str] = None
        groq_model: str = "llama-3.3-70b-versatile"
        groq_base_url: str = "https://api.groq.com/openai/v1"
        ai_suggestions_enabled: bool = True

        class Config:
            env_file = ".env"
            env_file_encoding = "utf-8"
            extra = "ignore"

        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            if not self.groq_api_key:
                self.groq_api_key = _dotenv_value("GROQ_API_KEY")
            self.groq_model = _dotenv_value("GROQ_MODEL") or self.groq_model
            self.groq_base_url = _dotenv_value("GROQ_BASE_URL") or self.groq_base_url
            self.cors_allow_origins = _dotenv_value("CORS_ALLOW_ORIGINS") or self.cors_allow_origins
            self.cors_allow_origin_regex = _dotenv_value("CORS_ALLOW_ORIGIN_REGEX") or self.cors_allow_origin_regex

        @property
        def cors_origins_list(self) -> List[str]:
            return _csv_values(self.cors_allow_origins)
else:
    class Settings:
        cors_allow_origins: str = "http://localhost:3000,http://localhost:5173,http://localhost:4173"
        cors_allow_origin_regex: Optional[str] = r"https://.*\.vercel\.app"
        tmp_dir: str = "tmp_uploads"
        tmp_file_ttl_hours: int = 24
        max_upload_mb: int = 10
        analysis_mode: str = "full"
        max_analysis_duration_seconds: int = 60
        analysis_sample_rate: int = 22050
        groq_api_key: Optional[str] = None
        groq_model: str = "llama-3.3-70b-versatile"
        groq_base_url: str = "https://api.groq.com/openai/v1"
        ai_suggestions_enabled: bool = True

        def __init__(self, *args, **kwargs):
            self.groq_api_key = _dotenv_value("GROQ_API_KEY")
            self.groq_model = _dotenv_value("GROQ_MODEL") or self.groq_model
            self.groq_base_url = _dotenv_value("GROQ_BASE_URL") or self.groq_base_url
            self.cors_allow_origins = _dotenv_value("CORS_ALLOW_ORIGINS") or self.cors_allow_origins
            self.cors_allow_origin_regex = _dotenv_value("CORS_ALLOW_ORIGIN_REGEX") or self.cors_allow_origin_regex

        @property
        def cors_origins_list(self) -> List[str]:
            return _csv_values(self.cors_allow_origins)
