from __future__ import annotations

import logging
import os
import sys
from contextlib import asynccontextmanager
from pathlib import Path

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

logging.basicConfig(
    level=logging.DEBUG if any("--debug" in a for a in sys.argv) else logging.INFO,
    format="%(asctime)s [%(levelname)-8s] %(name)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
_logger = logging.getLogger("audio_analyzer")

src_path = Path(__file__).resolve().parent / "src"
if str(src_path) not in sys.path:
    sys.path.insert(0, str(src_path))

try:
    from audio_analyzer.config import Settings
    from audio_analyzer.api.v1.routes import router as api_router
    from audio_analyzer.core.io import cleanup_temp_files
except Exception as exc:
    _logger.exception("Failed to import API router: %s", exc)
    raise


@asynccontextmanager
async def lifespan(app: FastAPI):
    removed = cleanup_temp_files()
    if removed:
        _logger.info("Removed %s stale temporary audio files", removed)
    _logger.info("Audio Analyzer backend started")
    yield
    _logger.info("Audio Analyzer backend stopped")


app = FastAPI(
    title="Audio Analyzer",
    description="Professional music track evaluation API with genre adaptive scoring.",
    version="1.0.0",
    lifespan=lifespan,
)

settings = Settings()

cors_env = os.getenv("CORS_ALLOW_ORIGINS", "http://localhost:3000")
allowed_origins = [origin.strip() for origin in cors_env.split(",")]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_origin_regex=settings.cors_allow_origin_regex,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/", include_in_schema=False)
async def root():
    return {"status": "ok", "service": "audio-analyzer"}


app.include_router(api_router, prefix="/api")

if __name__ == "__main__":
    module_dir = Path(__file__).resolve().parent
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=any("--reload" in a for a in sys.argv),
        app_dir=str(module_dir),
    )
