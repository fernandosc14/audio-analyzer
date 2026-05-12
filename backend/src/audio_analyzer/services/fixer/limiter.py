import numpy as np

def apply_limiter(y: np.ndarray, threshold_db: float = -0.5) -> np.ndarray:
	thresh_lin = 10.0 ** (threshold_db / 20.0)
	max_peak = float(np.max(np.abs(y))) if y.size else 0.0
	out = np.copy(y)
	if max_peak <= thresh_lin or max_peak == 0.0:
		return out

	scale = thresh_lin / (max_peak + 1e-12)
	out = out * scale
	out = np.tanh(out * 1.05) / 1.05
	return out

