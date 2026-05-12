import numpy as np
from typing import Dict, Any


def analyze_dynamics(y: np.ndarray) -> Dict[str, Any]:
    out: Dict[str, Any] = {"rms": None, "crest_factor": None, "dynamic_range_db": None}
    if y is None or y.size == 0:
        return out

    if y.ndim == 1:
        mono = y
    elif y.shape[0] <= 2:
        mono = np.mean(y, axis=0)
    else:
        mono = np.mean(y, axis=1)

    rms = float(np.sqrt(np.mean(mono ** 2)))
    peak = float(np.max(np.abs(mono)))
    out["rms"] = float(rms)

    try:
        out["crest_factor"] = float(peak / rms) if rms > 0 else None
    except Exception:
        out["crest_factor"] = None

    try:
        mags = 20.0 * np.log10(np.maximum(np.abs(mono), 1e-12))
        p95 = np.percentile(mags, 95)
        p5 = np.percentile(mags, 5)
        out["dynamic_range_db"] = float(p95 - p5)
    except Exception:
        out["dynamic_range_db"] = None

    out["over_compressed"] = out["dynamic_range_db"] is not None and out["dynamic_range_db"] < 6.0

    return out
