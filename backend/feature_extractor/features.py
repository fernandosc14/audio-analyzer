from typing import Dict
import librosa
import numpy as np


class AudioAnalyzer:

    @staticmethod
    def analyze(y: np.ndarray, sr: int = 22050) -> Dict[str, float]:
        loudness = float(np.sqrt(np.mean(y ** 2)))

        dynamic_range = float(
            np.mean(
                np.where(np.abs(y) > (10 ** (-30 / 20)), 1, 0)
            )
        )

        spectral_centroid_vals = librosa.feature.spectral_centroid(
            y=y, sr=sr
        )
        spectral_centroid = float(np.mean(spectral_centroid_vals))

        tempo, _ = librosa.beat.beat_track(y=y, sr=sr)

        onset_env = librosa.onset.onset_strength(y=y, sr=sr)
        beats = librosa.onset.onset_detect(
            onset_envelope=onset_env, sr=sr
        )
        beat_density = float(len(beats) / max(len(onset_env), 1))

        max_amplitude = np.max(np.abs(y))
        clipping = float(max_amplitude > 0.99)

        return {
            "loudness": loudness,
            "dynamic_range": dynamic_range,
            "spectral_centroid": spectral_centroid,
            "tempo": tempo,
            "beat_density": beat_density,
            "clipping": clipping,
        }
