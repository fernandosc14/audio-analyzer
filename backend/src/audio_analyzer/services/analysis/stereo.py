import numpy as np
from typing import Dict, Any


def analyze_stereo(y: np.ndarray) -> Dict[str, Any]:
    out: Dict[str, Any] = {"stereo_width": None, "phase_correlation": None, "ms_balance": None}
    if y is None or y.size == 0:
        return out

    if y.ndim == 1:
        out["stereo_width"] = 0.0
        out["phase_correlation"] = 1.0
        out["ms_balance"] = 0.0
        return out

    if y.shape[0] != 2 and y.shape[1] == 2:
        y = y.T

    left = y[0]
    right = y[1]

    mid = (left + right) / 2.0
    side = (left - right) / 2.0
    rms_mid = float((mid ** 2).mean()) ** 0.5
    rms_side = float((side ** 2).mean()) ** 0.5
    try:
        stereo_width = float(rms_side / (rms_mid + 1e-12))
    except Exception:
        stereo_width = 0.0

    try:
        corr = float(np.corrcoef(left, right)[0, 1])
    except Exception:
        corr = 0.0

    try:
        ms_balance = float((rms_mid - rms_side) / (rms_mid + rms_side + 1e-12))
    except Exception:
        ms_balance = 0.0

    out["stereo_width"] = stereo_width
    out["phase_correlation"] = corr
    out["ms_balance"] = ms_balance
    out["is_mono_like"] = corr > 0.98
    out["phase_issue"] = corr < 0.0

    return out
