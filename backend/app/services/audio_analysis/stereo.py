import numpy as np

def compute_stereo_width(y):
    if len(y.shape) < 2:
        return 0.0
    left = y[0]
    right = y[1]
    width = np.mean(np.abs(left - right))
    return float(width)
