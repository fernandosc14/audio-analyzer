import numpy as np
import librosa
from typing import Tuple


def _stft_gain_adjust(y: np.ndarray, sr: int, bands: Tuple[tuple, ...]) -> np.ndarray:
	if y.ndim == 2:
		if y.shape[0] <= 2:
			channels = [_stft_gain_adjust(channel, sr, bands) for channel in y]
			min_len = min(len(channel) for channel in channels)
			return np.vstack([channel[:min_len] for channel in channels])

		channels = [_stft_gain_adjust(y[:, channel], sr, bands) for channel in range(y.shape[1])]
		min_len = min(len(channel) for channel in channels)
		return np.column_stack([channel[:min_len] for channel in channels])

	n_fft = 4096
	hop_length = 1024
	S = librosa.stft(y, n_fft=n_fft, hop_length=hop_length)
	mags, phases = np.abs(S), np.angle(S)
	freqs = librosa.fft_frequencies(sr=sr, n_fft=n_fft)

	for (low, high, db_gain) in bands:
		idx = np.where((freqs >= low) & (freqs < high))[0]
		if idx.size == 0:
			continue
		gain = 10.0 ** (db_gain / 20.0)
		mags[idx, :] *= gain

	S_new = mags * np.exp(1j * phases)
	y_out = librosa.istft(S_new, hop_length=hop_length)
	return y_out


def reduce_low_end(y: np.ndarray, sr: int, low: int = 60, high: int = 120, reduction_db: float = 3.0) -> np.ndarray:
	return _stft_gain_adjust(y, sr, ((low, high, -abs(reduction_db)),))


def boost_highs(y: np.ndarray, sr: int, cutoff: int = 6000, boost_db: float = 2.0) -> np.ndarray:
	return _stft_gain_adjust(y, sr, ((cutoff, int(sr / 2), abs(boost_db)),))

