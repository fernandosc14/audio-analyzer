from typing import List

try:
    from pydantic_settings import BaseSettings
except Exception:
    try:
        from pydantic import BaseSettings
    except Exception:
        BaseSettings = None  # type: ignore


if BaseSettings:
    class Settings(BaseSettings):
        cors_allow_origins: List[str] = ["http://localhost:3000", "http://localhost:5173"]
        tmp_dir: str = "tmp_uploads"
        max_upload_mb: int = 50

        class Config:
            env_file = ".env"
            env_file_encoding = "utf-8"
else:
    class Settings:
        cors_allow_origins: List[str] = ["http://localhost:3000", "http://localhost:5173"]
        tmp_dir: str = "tmp_uploads"
        max_upload_mb: int = 50

        def __init__(self, *args, **kwargs):
            pass