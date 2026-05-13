import numpy as np
import librosa
from typing import Dict, Any

FREQ_BANDS = {
    "sub": (20, 60),
    "bass": (60, 250),
    "low_mid": (250, 500),
    "mid": (500, 2000),
    "high_mid": (2000, 6000),
    "high": (6000, 20000),
}


def _to_mono(y: np.ndarray) -> np.ndarray:
    if y.ndim == 1:
        return y
    if y.shape[0] <= 2:
        return np.mean(y, axis=0)
    return np.mean(y, axis=1)


def band_energy(y: np.ndarray, sr: int, low: float, high: float) -> float:
    S = np.abs(librosa.stft(y, n_fft=4096, hop_length=2048))
    freqs = librosa.fft_frequencies(sr=sr, n_fft=4096)
    idx = np.where((freqs >= low) & (freqs < high))[0]
    if idx.size == 0:
        return 0.0
    band = S[idx, :]
    return float(np.mean(band ** 2))


def analyze_spectrum(y: np.ndarray, sr: int) -> Dict[str, Any]:
    out: Dict[str, Any] = {f"energy_{k}": 0.0 for k in FREQ_BANDS.keys()}
    if y is None or y.size == 0:
        return out

    mono = _to_mono(y)

    n_fft = min(2048, max(256, int(2 ** np.floor(np.log2(max(256, mono.size))))))
    hop_length = n_fft
    spectrum = np.abs(librosa.stft(mono, n_fft=n_fft, hop_length=hop_length))
    power = spectrum ** 2
    freqs = librosa.fft_frequencies(sr=sr, n_fft=n_fft)

    energies = {}
    total = 0.0
    for name, (low, high) in FREQ_BANDS.items():
        idx = np.where((freqs >= low) & (freqs < min(high, sr / 2)))[0]
        e = float(np.mean(power[idx, :])) if idx.size else 0.0
        energies[name] = e
        total += e

    for name, e in energies.items():
        out[f"energy_{name}"] = float(e / total) if total > 0 else 0.0

    out["excessive_bass"] = out["energy_bass"] > 0.35
    out["muddy_mids"] = out["energy_low_mid"] > 0.25
    out["harsh_highs"] = out["energy_high_mid"] > 0.25
    out["weak_highs"] = out["energy_high"] < 0.05

    return out
