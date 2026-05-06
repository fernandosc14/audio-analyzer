from __future__ import annotations

import logging
from typing import Dict, Tuple

import numpy as np
from feature_extractor.features import AudioAnalyzer
from genre_adapters.genre_configs import load_config

_logger = logging.getLogger(__name__)

def _normalise(value: float, min_val: float, max_val: float) -> float:
    if max_val <= min_val:
        _logger.debug(
            "Invalid range (min=%s, max=%s) – returning 0 contribution", min_val, max_val
        )
        return 0.0
    clamped = max(min(value, max_val), min_val)
    contribution = (clamped - min_val) / (max_val - min_val)
    _logger.debug(
        "Normalised %s (raw=%s, range=[%s,%s]) → %s",
        "feature",
        value,
        min_val,
        max_val,
        contribution,
    )
    return contribution

def score_features(
    analysis: Dict[str, float], genre: str
) -> Tuple[float, Dict[str, Dict[str, float]]]:
    config = load_config(genre)
    _logger.debug("Scoring genre %s with config %s", genre, config)

    total_contrib = 0.0
    component_breakdown: Dict[str, Dict[str, float]] = {}

    for feature, (min_val, max_val) in config.items():
        raw_value = analysis.get(feature)
        if raw_value is None:
            _logger.warning(
                "Feature %s missing from analysis; treating as 0 contribution", feature
            )
            contribution = 0.0
        else:
            if isinstance(raw_value, np.ndarray):
                if raw_value.size == 1:
                    rv = float(raw_value.flatten()[0])
                else:
                    rv = float(np.mean(raw_value))
            elif isinstance(raw_value, (np.floating, np.integer)):
                rv = float(raw_value)
            else:
                try:
                    rv = float(raw_value)
                except Exception:
                    _logger.warning("Feature %s has non-numeric value %r", feature, raw_value)
                    rv = 0.0

            contribution = _normalise(rv, min_val, max_val)
        total_contrib += contribution
        component_breakdown[feature] = {
            "value": rv if raw_value is not None else float("nan"),
            "range": (min_val, max_val),
            "contribution": contribution,
        }

    if config:
        average = total_contrib / len(config)
    else:
        _logger.error("Genre configuration is empty - returning 0 score")
        average = 0.0

    total_score_float = average * 100
    total_score = int(round(total_score_float))
    _logger.info("Generated score %d for genre %s", total_score, genre)
    return total_score, component_breakdown

def evaluate_track(y: float, sr: int, genre: str) -> Tuple[float, Dict[str, Dict[str, float]]]:
    analysis = AudioAnalyzer.analyze(y, sr)
    return score_features(analysis, genre)
