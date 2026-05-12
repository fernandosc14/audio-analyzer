import numpy as np
from typing import Dict, Any


def analyze_clipping(y: np.ndarray) -> Dict[str, Any]:
    out: Dict[str, Any] = {"clipping": False, "clipping_count": 0, "max_peak": None}
    if y is None or y.size == 0:
        return out

    if y.ndim == 1:
        mono = y
    elif y.shape[0] <= 2:
        mono = np.mean(y, axis=0)
    else:
        mono = np.mean(y, axis=1)
    peak = float(np.max(np.abs(mono)))
    out["max_peak"] = float(peak)

    threshold = 0.999
    clip_count = int((np.abs(mono) >= threshold).sum())
    out["clipping"] = clip_count > 0
    out["clipping_count"] = clip_count

    return out
