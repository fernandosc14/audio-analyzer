import numpy as np

def detect_clipping(y):
    return bool(np.any(np.abs(y) >= 1.0))
