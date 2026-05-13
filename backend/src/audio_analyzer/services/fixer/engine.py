from typing import Dict, Any, List
from pathlib import Path
import re
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

from ...core.io import TMP_DIR
from ...config import Settings
from ..analysis.features import AudioAnalyzer
from ..analysis.issues import detect_issues
from ..scoring import score_features
from audio_analyzer.adapters.genre_configs import load_config

from .eq import reduce_low_end, boost_highs
from .limiter import apply_limiter
from .export import save_wav, export_mp3


def _load_audio(path: str, settings: Settings):
    if settings.analysis_mode.lower() == "full":
        y, sr = sf.read(path, always_2d=False)
        y = y.astype("float32")
        if y.ndim == 2 and y.shape[1] <= 2 < y.shape[0]:
            y = y.T
        return y, int(sr)

    y, sr = sf.read(path, always_2d=True)
    y = y.T.astype("float32", copy=False)
    target_sr = settings.analysis_sample_rate
    if target_sr > 0 and sr != target_sr:
        gcd = np.gcd(int(sr), int(target_sr))
        y = resample_poly(y, target_sr // gcd, sr // gcd, axis=-1).astype("float32", copy=False)
        sr = target_sr
    return y, int(sr)


def _save_wav(path: str, y, sr):
    save_wav(path, y, sr)


def _target_lufs_for_genre(genre: str, current_lufs: Any) -> float | None:
    try:
        current = float(current_lufs)
    except Exception:
        return None

    low, high = load_config(genre or "").get("loudness", (-14.0, -8.0))
    if low <= current <= high:
        return None

    return low if current < low else high


def _normalize_loudness(y, analysis: Dict[str, Any], target_lufs: float, ceiling_db: float = -1.0):
    current_lufs = analysis.get("integrated_lufs")
    if current_lufs is None:
        return y

    gain_db = float(target_lufs) - float(current_lufs)
    gain = 10.0 ** (gain_db / 20.0)
    out = y * gain

    ceiling = 10.0 ** (ceiling_db / 20.0)
    peak = float(np.max(np.abs(out))) if out.size else 0.0
    if peak > ceiling:
        out = out * (ceiling / (peak + 1e-12))
    return out.astype("float32")


def _evaluate(y, sr: int, genre: str, applied: List[str]) -> Dict[str, Any]:
    analysis = AudioAnalyzer.analyze(y, sr)
    issues = detect_issues(analysis)
    score, breakdown = score_features(analysis, genre, issues=issues)
    return {
        "audio": y,
        "analysis": analysis,
        "issues": issues,
        "score": int(score),
        "breakdown": breakdown,
        "applied": list(applied),
    }


def _fixed_filename(path: str) -> str:
    stem = Path(path).stem
    while True:
        cleaned = re.sub(r"^orig_[0-9a-fA-F]{32}_", "", stem)
        if cleaned == stem:
            break
        stem = cleaned

    safe_stem = re.sub(r'[<>:"/\\|?*]+', "_", stem).strip(" ._")
    return f"fixed_{safe_stem or 'track'}.wav"


def process_file(path: str, genre: str = "", aggressive: bool = False) -> Dict[str, Any]:
    settings = Settings()
    y, sr = _load_audio(path, settings)
    original_candidate = _evaluate(y, sr, genre, [])
    original = original_candidate["analysis"]
    issues = original_candidate["issues"]
    orig_score = original_candidate["score"]

    candidates = [original_candidate]
    y_work = np.copy(y)
    applied: List[str] = []

    peak_db = original.get("true_peak_dbfs") or original.get("peak_dbfs")
    try:
        peak_db_val = float(peak_db) if peak_db is not None else None
    except Exception:
        peak_db_val = None

    limiter_threshold = -1.0 if aggressive else -0.5
    if any(i.get("type") == "clipping" for i in issues) or (peak_db_val is not None and peak_db_val > limiter_threshold):
        y_work = apply_limiter(y_work, threshold_db=limiter_threshold)
        applied.append(f"Limiter applied at {limiter_threshold} dBFS")
        if settings.analysis_mode.lower() == "full":
            candidates.append(_evaluate(y_work, sr, genre, applied))

    can_run_spectral_fix = settings.analysis_mode.lower() == "full" or y_work.shape[-1] <= sr * 45
    if can_run_spectral_fix and any(i.get("type") in {"excessive_bass", "muddy_mids"} for i in issues):
        reduction = 3.0 if aggressive else 2.0
        y_work = reduce_low_end(y_work, sr, low=60, high=250, reduction_db=reduction)
        applied.append(f"Low-end cleanup applied ({reduction:g} dB)")
        if settings.analysis_mode.lower() == "full":
            candidates.append(_evaluate(y_work, sr, genre, applied))

    if can_run_spectral_fix and any(i.get("type") == "weak_highs" for i in issues):
        boost = 2.0 if aggressive else 1.25
        y_work = boost_highs(y_work, sr, cutoff=6000, boost_db=boost)
        applied.append(f"High-frequency lift applied ({boost:g} dB)")
        if settings.analysis_mode.lower() == "full":
            candidates.append(_evaluate(y_work, sr, genre, applied))

    if settings.analysis_mode.lower() == "full" and candidates:
        working_candidate = candidates[-1]
    else:
        working_candidate = _evaluate(y_work, sr, genre, applied)
        candidates.append(working_candidate)

    target_lufs = _target_lufs_for_genre(genre, working_candidate["analysis"].get("integrated_lufs"))
    if target_lufs is not None:
        y_work = _normalize_loudness(y_work, working_candidate["analysis"], target_lufs)
        applied.append(f"Loudness normalized toward {target_lufs:g} LUFS")
        candidates.append(_evaluate(y_work, sr, genre, applied))

    best = max(
        candidates,
        key=lambda c: (
            c["score"],
            -len(c["issues"]),
            1 if c["applied"] else 0,
        ),
    )

    fix_applied = bool(best["applied"]) and (
        best["score"] > orig_score or len(best["issues"]) < len(issues)
    )

    if fix_applied:
        fixed_name = _fixed_filename(path)
        fixed_path = TMP_DIR / fixed_name
        try:
            fixed_path.unlink(missing_ok=True)
            fixed_path.with_suffix(".mp3").unlink(missing_ok=True)
        except Exception:
            pass
        _save_wav(str(fixed_path), best["audio"], sr)
        exported = export_mp3(str(fixed_path))
        download_url = f"/api/storage/{Path(exported).name}"
        fixed_analysis = best["analysis"]
        fixed_score = best["score"]
        fixed_issues = best["issues"]
        applied = best["applied"]
    else:
        download_url = f"/api/storage/{Path(path).name}"
        fixed_analysis = original
        fixed_score = orig_score
        fixed_issues = issues
        applied = ["not_applied_better_original"]

    return {
        "fixed_path": download_url,
        "applied_fixes": applied,
        "fix_applied": fix_applied,
        "original_analysis": original,
        "fixed_analysis": fixed_analysis,
        "original_score": int(orig_score),
        "fixed_score": int(fixed_score),
        "issues": issues,
        "fixed_issues": fixed_issues,
    }
