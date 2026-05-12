from typing import Dict, Tuple

Range = Tuple[float, float]

_DEFAULT_CONFIG: Dict[str, Range] = {
    "loudness": (-14.0, -2.0),
    "dynamic_range": (0.4, 0.8),
    "spectral_centroid": (200.0, 3000.0),
    "tempo": (100.0, 150.0),
    "beat_density": (0.5, 1.0),
    "clipping": (0.0, 0.1),
}

GENRE_CONFIGS: Dict[str, Dict[str, Range]] = {
    "dubstep": {
        "loudness": (-8.0, -3.5),
        "dynamic_range": (0.2, 0.45),
        "spectral_centroid": (800.0, 3500.0),
        "tempo": (135.0, 145.0),
        "beat_density": (0.85, 1.1),
        "clipping": (0.0, 0.15),
    },
    "classical": {
        "loudness": (-28.0, -12.0),
        "dynamic_range": (0.6, 1.0),
        "spectral_centroid": (200.0, 2000.0),
        "tempo": (60.0, 120.0),
        "beat_density": (0.1, 0.4),
        "clipping": (0.0, 0.02),
    },
    "rock": {
        "loudness": (-11.0, -5.0),
        "dynamic_range": (0.4, 0.75),
        "spectral_centroid": (800.0, 4000.0),
        "tempo": (90.0, 150.0),
        "beat_density": (0.5, 1.0),
        "clipping": (0.0, 0.12),
    },
    "pop": {
        "loudness": (-10.0, -5.0),
        "dynamic_range": (0.3, 0.6),
        "spectral_centroid": (1000.0, 4000.0),
        "tempo": (90.0, 130.0),
        "beat_density": (0.5, 0.9),
        "clipping": (0.0, 0.1),
    },
    "hiphop": {
        "loudness": (-11.0, -6.0),
        "dynamic_range": (0.3, 0.65),
        "spectral_centroid": (500.0, 2500.0),
        "tempo": (70.0, 100.0),
        "beat_density": (0.6, 0.95),
        "clipping": (0.0, 0.1),
    },
}


def load_config(genre: str) -> Dict[str, Range]:
    key = genre.lower()
    return GENRE_CONFIGS.get(key, _DEFAULT_CONFIG)
