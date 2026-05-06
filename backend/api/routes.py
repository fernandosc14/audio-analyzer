from __future__ import annotations

import io
import logging
from typing import Any, Dict

from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from fastapi.responses import JSONResponse

import librosa
import numpy as np

from feedback_formatter.formatters import format_feedback

router = APIRouter(prefix="/api")
_logger = logging.getLogger(__name__)

@router.post(
    "/analyze",
    response_model=Dict[str, Any],
    summary="Analyze uploaded audio track",
    responses={
        200: {"description": "Successful analysis"},
        400: {"description": "Invalid request or unreadable audio"},
        413: {"description": "File too large"},
        500: {"description": "Internal analysis error"},
    },
)
async def analyze_track(
    file: UploadFile = File(..., description="Audio file (WAV, MP3, FLAC, OGG, etc.)"),
    genre: str = Form(..., description="Selected music genre (e.g. 'dubstep', 'classical')"),
) -> JSONResponse:
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file uploaded")

    MAX_SIZE = 50 * 1024 * 1024  # 50 MB
    contents = await file.read()
    if len(contents) > MAX_SIZE:
        raise HTTPException(status_code=413, detail="File exceeds 50 MB limit")
    if not contents:
        raise HTTPException(status_code=400, detail="Uploaded file is empty")

    try:
        audio_io = io.BytesIO(contents)
        y: np.ndarray
        sr: int
        y, sr = librosa.load(audio_io, sr=None, mono=True)
    except Exception as exc:
        _logger.warning("Librosa failed to load %s: %s", file.filename, exc)
        raise HTTPException(status_code=400, detail=f"Could not decode audio: {exc}")

    if y.size == 0:
        raise HTTPException(status_code=400, detail="Audio data is empty after decoding")

    try:
        result: Dict[str, Any] = format_feedback(y, sr, genre)
    except Exception as exc:
        _logger.exception("Analysis pipeline failed for %s", file.filename)
        raise HTTPException(status_code=500, detail=f"Analysis error: {exc}")

    from utils.types import convert_all
    
    result = convert_all(result)
    return JSONResponse(content=result)


@router.get("/genres", summary="List supported genres")
async def list_genres() -> JSONResponse:
    from backend.genre_adapters.genre_configs import GENRE_CONFIGS

    return JSONResponse(content=sorted(GENRE_CONFIGS.keys()))


@router.get("/health", summary="Service health check")
async def health_check() -> Dict[str, str]:
    return {"status": "ok"}
