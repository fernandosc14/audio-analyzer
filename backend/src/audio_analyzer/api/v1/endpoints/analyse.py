from fastapi import APIRouter, File, Form, UploadFile, HTTPException
import io
import uuid
from fastapi.encoders import jsonable_encoder

import numpy as np
import librosa

from audio_analyzer.core.io import write_temp_file
from audio_analyzer.services.analysis.features import AudioAnalyzer
from audio_analyzer.services.scoring import score_features
from audio_analyzer.services.scoring import get_score_label
from audio_analyzer.adapters.genre_configs import load_config
from audio_analyzer.models.schemas import AnalysisResponse
from audio_analyzer.config import Settings
from audio_analyzer.services.analysis.issues import detect_issues

router = APIRouter()

@router.post("/", response_model=AnalysisResponse)
async def analyze_track(file: UploadFile = File(...), genre: str = Form(...)):
    settings = Settings()
    contents = await file.read()
    if not contents:
        raise HTTPException(status_code=400, detail="Empty file")
    # enforce reasonable size
    if len(contents) > settings.max_upload_mb * 1024 * 1024:
        raise HTTPException(status_code=413, detail="File too large")

    source_name = f"orig_{uuid.uuid4().hex}_{file.filename}"
    write_temp_file(source_name, contents)

    try:
        audio_io = io.BytesIO(contents)
        y, sr = librosa.load(audio_io, sr=None, mono=False)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Could not decode audio: {exc}")

    analysis = AudioAnalyzer.analyze(y, sr)
    # rule-based issue detection
    issues = detect_issues(analysis)
    score, breakdown = score_features(analysis, genre, issues=issues)
    score_label = get_score_label(score)
    genre_cfg = load_config(genre)

    # Prepare frontend-friendly shape: include `metrics`, `issues`, and `ai_suggestions`.
    # build simple AI-ready suggestions from detected issues
    suggestion_map = {
        "clipping": "Apply a gentle limiter and reduce peaks around transient regions.",
        "excessive_bass": "Reduce 60-120Hz with a gentle bell cut to tighten low-end.",
        "weak_highs": "Boost presence around 6-12kHz carefully to restore air.",
        "over_compressed": "Reduce compression ratio or increase attack to restore dynamics.",
        "phase_issue": "Check stereo phase and consider mid/side correction.",
        "mono_like": "Consider widening techniques to add stereo interest.",
    }

    ai_suggestions = [suggestion_map.get(i["type"], i.get("message")) for i in issues]

    payload = {
        "genre": genre,
        "score": int(score),
        "score_label": score_label,
        "source_path": f"/api/storage/{source_name}",
        "source_filename": file.filename,
        "features": analysis,
        "metrics": analysis,
        "score_breakdown": breakdown,
        "genre_cfg": genre_cfg,
        "issues": issues,
        "ai_suggestions": ai_suggestions,
    }
    return jsonable_encoder(payload)
