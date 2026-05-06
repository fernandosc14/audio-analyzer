from __future__ import annotations

from typing import Literal, NotRequired, TypedDict

import numpy as np

def to_serializable(val):
    if isinstance(val, np.ndarray):
        if val.size == 1:
            return float(val.flatten()[0])
        return val.tolist()
    if isinstance(val, (np.floating, np.integer)):
        return float(val)
    return val

def convert_all(obj):
    if isinstance(obj, dict):
        return {k: convert_all(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [convert_all(v) for v in obj]
    else:
        return to_serializable(obj)

class ExtractedFeatures(TypedDict):
    loudness: float
    dynamic_range: float
    spectral_centroid: float
    tempo: float
    beat_density: float
    clipping: float


class Contribution(TypedDict):
    value: float
    range: tuple[float, float]
    contribution: float


class ScoreBreakdown(TypedDict):
    loudness: Contribution
    dynamic_range: Contribution
    spectral_centroid: Contribution
    tempo: Contribution
    beat_density: Contribution
    clipping: Contribution

class IssuePayload(TypedDict):
    code: str
    title: str
    severity: Literal["critical", "high", "medium", "low", "info"]
    message: str
    suggestion: str
    feature: NotRequired[str]
    actual: float
    expected_range: tuple[float, float]

class AnalyzeRequest(TypedDict):
    genre: str


class AnalyzeResponseSuccess(TypedDict):
    genre: str
    score: float
    features: ExtractedFeatures
    score_breakdown: ScoreBreakdown
    issues: list[IssuePayload]
    suggestions: list[str]
    summary: str


class AnalyzeResponseError(TypedDict):
    error: Literal["analysis_failed", "invalid_request", "server_error"]
    message: str
    detail: NotRequired[str]

AnalysisResult = AnalyzeResponseSuccess
AnalyzeRequestBody = dict[str, str]
