import numpy as np
import librosa
from typing import Dict, Any

from audio_analyzer.services.analysis import loudness as loudness_mod
from audio_analyzer.services.analysis import spectrum as spectrum_mod
from audio_analyzer.services.analysis import dynamics as dynamics_mod
from audio_analyzer.services.analysis import stereo as stereo_mod
from audio_analyzer.services.analysis import clipping as clipping_mod


class AudioAnalyzer:
    @staticmethod
    def analyze(y: np.ndarray, sr: int) -> Dict[str, Any]:
        if y is not None and y.ndim == 2 and y.shape[1] <= 2 < y.shape[0]:
            y = y.T

        out: Dict[str, Any] = {}
        try:
            rms = float(np.sqrt(np.mean(y ** 2))) if y.size else 0.0
            out["rms_dbfs"] = -120.0 if rms <= 0 else 20.0 * np.log10(rms)
        except Exception:
            out["rms_dbfs"] = None

        # tempo
        try:
            tempo, _ = librosa.beat.beat_track(y=y, sr=sr, trim=False)
            out["tempo"] = float(tempo)
        except Exception:
            out["tempo"] = None

        # spectral centroid (Hz)
        try:
            sc = librosa.feature.spectral_centroid(y=y, sr=sr)
            out["spectral_centroid"] = float(np.mean(sc)) if sc.size else None
        except Exception:
            out["spectral_centroid"] = None

        # loudness details
        try:
            loud = loudness_mod.analyze_loudness(y, sr)
            out.update(loud)
        except Exception:
            out.update({"integrated_lufs": None, "peak_dbfs": None, "true_peak_dbfs": None})

        # spectrum
        try:
            spec = spectrum_mod.analyze_spectrum(y, sr)
            out.update(spec)
        except Exception:
            pass

        # dynamics
        try:
            dyn = dynamics_mod.analyze_dynamics(y)
            out.update(dyn)
        except Exception:
            pass

        # stereo
        try:
            st = stereo_mod.analyze_stereo(y)
            out.update(st)
        except Exception:
            pass

        # clipping
        try:
            clip = clipping_mod.analyze_clipping(y)
            out.update(clip)
        except Exception:
            pass

        try:
            if out.get("peak_dbfs") is not None:
                out["loudness_dbfs"] = out.get("peak_dbfs")
            elif out.get("rms_dbfs") is not None:
                out["loudness_dbfs"] = out.get("rms_dbfs")
            else:
                out["loudness_dbfs"] = None
        except Exception:
            out["loudness_dbfs"] = None

        return out
