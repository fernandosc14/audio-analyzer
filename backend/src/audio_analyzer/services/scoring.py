from typing import Dict, Any, Tuple, List, Optional
import math

from audio_analyzer.adapters.genre_configs import load_config, normalize_genre


def get_score_label(score: int) -> str:
    if score >= 85:
        return "Excellent"
    if score >= 70:
        return "Good"
    if score >= 45:
        return "Needs Improvement"
    return "Poor"


def _range_penalty(value: Any, target_range: Tuple[float, float], scale: float, cap: int) -> int:
    if value is None:
        return 0
    try:
        numeric = float(value)
    except Exception:
        return 0

    if not math.isfinite(numeric):
        return 0

    low, high = target_range
    if low <= numeric <= high:
        return 0

    distance = low - numeric if numeric < low else numeric - high
    try:
        if not math.isfinite(distance):
            return 0
        return min(cap, int(round(distance * scale)))
    except Exception:
        return 0


def score_features(analysis: Dict[str, Any], genre: str, issues: Optional[List[Dict[str, Any]]] = None) -> Tuple[int, Dict[str, Any]]:
    base = 100
    breakdown: Dict[str, Any] = {"base": base}

    normalized_genre = normalize_genre(genre or "")
    genre_cfg = load_config(normalized_genre)
    breakdown["genre"] = normalized_genre
    breakdown["targets"] = genre_cfg

    loud = None
    if analysis.get("integrated_lufs") is not None:
        loud = analysis.get("integrated_lufs")
    elif analysis.get("loudness_dbfs") is not None:
        loud = analysis.get("loudness_dbfs")

    loud_penalty = _range_penalty(loud, genre_cfg.get("loudness", (-14.0, -8.0)), scale=3.0, cap=30)
    breakdown["loudness_penalty"] = loud_penalty

    issue_penalty = 0
    if issues:
        for it in issues:
            t = it.get("type")
            if t == "clipping":
                issue_penalty += 25
            elif t == "excessive_bass":
                issue_penalty += 10
            elif t == "weak_highs":
                issue_penalty += 6
            elif t == "muddy_mids":
                issue_penalty += 7
            elif t == "harsh_highs":
                issue_penalty += 7
            elif t == "over_compressed":
                issue_penalty += 12
            elif t == "phase_issue":
                issue_penalty += 8
            elif t == "mono_like":
                issue_penalty += 5
    breakdown["issue_penalty"] = issue_penalty

    dyn_penalty = 0
    dr = analysis.get("dynamic_range_db")
    if dr is not None:
        min_dr_by_genre = {
            "dubstep": 5.0,
            "electronic": 5.5,
            "pop": 6.0,
            "hiphop": 6.0,
            "funk": 6.0,
            "rock": 7.0,
            "jazz": 10.0,
            "classical": 12.0,
        }
        min_dr = min_dr_by_genre.get(normalized_genre, 8.0)
        if float(dr) < min_dr:
            dyn_penalty = min(14, int(round((min_dr - float(dr)) * 2)))
    breakdown["dynamics_penalty"] = dyn_penalty

    spectral_penalty = _range_penalty(
        analysis.get("spectral_centroid"),
        genre_cfg.get("spectral_centroid", (200.0, 3000.0)),
        scale=0.004,
        cap=10,
    )
    breakdown["spectral_penalty"] = spectral_penalty

    tempo_penalty = _range_penalty(
        analysis.get("tempo"),
        genre_cfg.get("tempo", (60.0, 180.0)),
        scale=0.25,
        cap=8,
    )
    breakdown["tempo_penalty"] = tempo_penalty

    total_penalty = loud_penalty + issue_penalty + dyn_penalty + spectral_penalty + tempo_penalty
    score = max(0, base - total_penalty)

    breakdown["total_penalty"] = total_penalty
    breakdown["score"] = score

    return int(score), breakdown
