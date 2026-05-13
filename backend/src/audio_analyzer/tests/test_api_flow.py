import io
from pathlib import Path

import numpy as np
import soundfile as sf
from fastapi.testclient import TestClient

from main import app
from audio_analyzer.core.io import TMP_DIR


def _wav_bytes(duration_seconds: float = 1.0, sr: int = 22050) -> bytes:
    t = np.linspace(0.0, duration_seconds, int(sr * duration_seconds), endpoint=False)
    tone = 0.2 * np.sin(2.0 * np.pi * 440.0 * t)
    buffer = io.BytesIO()
    sf.write(buffer, tone.astype("float32"), sr, format="WAV")
    buffer.seek(0)
    return buffer.read()


def test_analyze_returns_score_and_reusable_source_path():
    client = TestClient(app)
    response = client.post(
        "/api/analyze/",
        data={"genre": "eletronica"},
        files={"file": ("tone.wav", _wav_bytes(), "audio/wav")},
    )

    assert response.status_code == 200
    payload = response.json()

    assert isinstance(payload["score"], int)
    assert payload["genre"] == "electronic"
    assert payload["source_path"].startswith("/api/storage/orig_")
    assert payload["source_filename"] == "tone.wav"
    assert isinstance(payload["metrics"], dict)
    assert isinstance(payload["issues"], list)
    assert isinstance(payload["suggestions"], list)
    assert payload["suggestions_source"] in {"rules", "groq"}

    stored_name = payload["source_path"].split("/")[-1]
    assert (Path(TMP_DIR) / stored_name).exists()


def test_analyze_accepts_path_without_trailing_slash():
    client = TestClient(app)
    response = client.post(
        "/api/analyze",
        data={"genre": "pop"},
        files={"file": ("tone.wav", _wav_bytes(), "audio/wav")},
    )

    assert response.status_code == 200
    assert response.history == []


def test_vercel_preview_origin_is_allowed():
    client = TestClient(app)
    response = client.options(
        "/api/analyze",
        headers={
            "Origin": "https://audio-analyzer-bwusvi69w-fernandosc14s-projects.vercel.app",
            "Access-Control-Request-Method": "POST",
        },
    )

    assert response.status_code == 200
    assert (
        response.headers["access-control-allow-origin"]
        == "https://audio-analyzer-bwusvi69w-fernandosc14s-projects.vercel.app"
    )


def test_fix_accepts_source_path_and_storage_downloads_result():
    client = TestClient(app)
    analyze_response = client.post(
        "/api/analyze/",
        data={"genre": "pop"},
        files={"file": ("tone.wav", _wav_bytes(), "audio/wav")},
    )
    assert analyze_response.status_code == 200
    source_path = analyze_response.json()["source_path"]

    fix_response = client.post(
        "/api/fix/",
        data={"source_path": source_path, "genre": "pop", "aggressive": "false"},
    )

    assert fix_response.status_code == 200
    fix_payload = fix_response.json()

    assert fix_payload["fixed_path"].startswith("/api/storage/")
    assert isinstance(fix_payload["original_score"], int)
    assert isinstance(fix_payload["fixed_score"], int)
    assert isinstance(fix_payload["applied_fixes"], list)

    fixed_name = fix_payload["fixed_path"].split("/")[-1]
    download_response = client.get(f"/api/storage/{fixed_name}")

    assert download_response.status_code == 200
    assert download_response.content
