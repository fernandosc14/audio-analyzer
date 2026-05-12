import numpy as np
from typing import Tuple


def simple_compress(y: np.ndarray, threshold_db: float = -12.0, ratio: float = 1.25, sr: int = 44100, attack_ms: float = 5.0, release_ms: float = 200.0) -> np.ndarray:
	if y is None or y.size == 0:
		return y

	mono = False
	channel_first = False
	out = y.copy()
	if out.ndim == 1:
		mono = True
		out = out[:, None]
	elif out.ndim == 2 and out.shape[0] <= 2 < out.shape[1]:
		channel_first = True
		out = out.T

	attack_tc = np.exp(-1.0 / (0.001 * attack_ms * sr))
	release_tc = np.exp(-1.0 / (0.001 * release_ms * sr))

	thresh_lin = 10.0 ** (threshold_db / 20.0)

	env = np.max(np.abs(out), axis=1)

	env_smooth = np.zeros_like(env)
	a = 0.0
	for i in range(len(env)):
		if env[i] > a:
			a = attack_tc * a + (1 - attack_tc) * env[i]
		else:
			a = release_tc * a + (1 - release_tc) * env[i]
		env_smooth[i] = a

	gain = np.ones_like(env_smooth)
	above = env_smooth > thresh_lin
	if np.any(above):
		over_db = 20.0 * np.log10(np.maximum(env_smooth[above], 1e-12) / thresh_lin)
		reduced_db = over_db / ratio
		gain_lin = 10.0 ** ((-reduced_db) / 20.0)
		gain[above] = gain_lin

	out = (out.T * gain).T

	if mono:
		return out[:, 0]
	if channel_first:
		return out.T
	return out

