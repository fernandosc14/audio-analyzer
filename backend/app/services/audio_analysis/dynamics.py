import numpy as np

def compute_rms(y):
    return float(np.sqrt(np.mean(y**2)))

def compute_dynamic_range(y):
    peak = np.max(np.abs(y))
    rms = compute_rms(y)
    return float(peak - rms)
