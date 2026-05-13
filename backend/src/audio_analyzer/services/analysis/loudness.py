import numpy as np
from typing import Dict, Any
from scipy.signal import resample_poly

from audio_analyzer.config import Settings

try:
    import pyloudnorm as pyln
except Exception:
    pyln = None

def _ensure_samples_channels(y: np.ndarray) -> np.ndarray:
    if y is None:
        return y
    if y.ndim == 1:
        return y
    if y.ndim == 2:
        # if shape (channels, samples) transpose
        if y.shape[0] <= 2 and y.shape[0] != y.shape[1]:
            return y.T
        return y
    return y


def _true_peak_excerpt(y_proc: np.ndarray, sr: int, seconds: int = 30) -> np.ndarray:
    max_samples = max(1, int(sr * seconds))
    return y_proc[:max_samples]


def analyze_loudness(y: np.ndarray, sr: int) -> Dict[str, Any]:
    out: Dict[str, Any] = {
        "integrated_lufs": None,
        "peak_dbfs": None,
        "true_peak_dbfs": None,
    }

    if y is None or y.size == 0:
        return out

    settings = Settings()
    full_mode = settings.analysis_mode.lower() == "full"
    y_proc = _ensure_samples_channels(y)
    try:
        if pyln is not None and (full_mode or y_proc.shape[0] <= 1_500_000):
            meter = pyln.Meter(sr)
            lufs = meter.integrated_loudness(y_proc)
            out["integrated_lufs"] = float(lufs)
    except Exception:
        out["integrated_lufs"] = None

    try:
        peak = float(np.max(np.abs(y)))
        out["peak_dbfs"] = float(-120.0 if peak <= 0 else 20.0 * np.log10(peak))
    except Exception:
        out["peak_dbfs"] = None

    try:
        excerpt = y_proc if full_mode else _true_peak_excerpt(y_proc, sr)
        y_up = resample_poly(excerpt, 4, 1, axis=0)
        true_peak = float(np.max(np.abs(y_up)))
        out["true_peak_dbfs"] = float(-120.0 if true_peak <= 0 else 20.0 * np.log10(true_peak))
    except Exception:
        out["true_peak_dbfs"] = out.get("peak_dbfs")

    return out
