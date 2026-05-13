from fastapi import APIRouter, File, Form, UploadFile, HTTPException
import io
import logging
import time
import uuid
from fastapi.encoders import jsonable_encoder

import numpy as np
import librosa

from audio_analyzer.core.io import write_temp_file
from audio_analyzer.services.analysis.features import AudioAnalyzer
from audio_analyzer.services.scoring import score_features
from audio_analyzer.services.scoring import get_score_label
from audio_analyzer.adapters.genre_configs import load_config, normalize_genre
from audio_analyzer.models.schemas import AnalysisResponse
from audio_analyzer.config import Settings
from audio_analyzer.services.analysis.issues import detect_issues
from audio_analyzer.services.suggestions import generate_suggestions

router = APIRouter()
_logger = logging.getLogger(__name__)


@router.post("", response_model=AnalysisResponse, include_in_schema=False)
@router.post("/", response_model=AnalysisResponse)
async def analyze_track(file: UploadFile = File(...), genre: str = Form(...)):
    started_at = time.perf_counter()
    settings = Settings()
    contents = await file.read()
    if not contents:
        raise HTTPException(status_code=400, detail="Empty file")
    # enforce reasonable size
    if len(contents) > settings.max_upload_mb * 1024 * 1024:
        raise HTTPException(status_code=413, detail="File too large")

    _logger.info(
        "Starting analysis for %s (%0.2f MB, genre=%s)",
        file.filename,
        len(contents) / (1024 * 1024),
        genre,
    )

    source_name = f"orig_{uuid.uuid4().hex}_{file.filename}"
    write_temp_file(source_name, contents)

    try:
        audio_io = io.BytesIO(contents)
        duration = settings.max_analysis_duration_seconds
        y, sr = librosa.load(
            audio_io,
            sr=settings.analysis_sample_rate,
            mono=False,
            duration=duration if duration > 0 else None,
        )
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Could not decode audio: {exc}")
    _logger.info(
        "Decoded %s at %s Hz with max duration %ss",
        file.filename,
        sr,
        settings.max_analysis_duration_seconds,
    )

    normalized_genre = normalize_genre(genre)
    _logger.info("Extracting features for %s", file.filename)
    analysis = AudioAnalyzer.analyze(y, sr)
    _logger.info("Extracted features for %s", file.filename)
    issues = detect_issues(analysis)
    score, breakdown = score_features(analysis, normalized_genre, issues=issues)
    score_label = get_score_label(score)
    genre_cfg = load_config(normalized_genre)

    suggestions, suggestions_source = generate_suggestions(
        analysis=analysis,
        genre=normalized_genre,
        score=int(score),
        issues=issues,
        settings=settings,
    )
    _logger.info(
        "Finished analysis for %s in %0.2fs (score=%s, suggestions=%s)",
        file.filename,
        time.perf_counter() - started_at,
        int(score),
        suggestions_source,
    )

    payload = {
        "genre": normalized_genre,
        "score": int(score),
        "score_label": score_label,
        "source_path": f"/api/storage/{source_name}",
        "source_filename": file.filename,
        "features": analysis,
        "metrics": analysis,
        "score_breakdown": breakdown,
        "genre_cfg": genre_cfg,
        "issues": issues,
        "suggestions": suggestions,
        "suggestions_source": suggestions_source,
        "ai_suggestions": suggestions,
    }
    return jsonable_encoder(payload)
