import numpy as np

def compute_band_energy(y, sr):
    fft = np.fft.rfft(y)
    fft_magnitude = np.abs(fft)
    freqs = np.fft.rfftfreq(len(y), 1/sr)

    low_band = (20, 250)
    mid_band = (250, 4000)
    high_band = (4000, sr/2)

    low_energy = np.mean(fft_magnitude[(freqs >= low_band[0]) & (freqs < low_band[1])])
    mid_energy = np.mean(fft_magnitude[(freqs >= mid_band[0]) & (freqs < mid_band[1])])
    high_energy = np.mean(fft_magnitude[(freqs >= high_band[0]) & (freqs < high_band[1])])

    return {
        "low_energy": float(low_energy),
        "mid_energy": float(mid_energy),
        "high_energy": float(high_energy),
    }
