from __future__ import annotations

import logging
from dataclasses import dataclass, field
from typing import Dict, List, Tuple

from feature_extractor.features import AudioAnalyzer
from genre_adapters.genre_configs import load_config

_logger = logging.getLogger(__name__)

class Severity:
    """Constants for issue severity ordering."""

    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"

    ORDER = {
        INFO: 0,
        LOW: 1,
        MEDIUM: 2,
        HIGH: 3,
        CRITICAL: 4,
    }


@dataclass
class Issue:
    code: str
    title: str
    severity: str
    message: str
    suggestion: str
    feature: str = ""
    expected: Tuple[float, float] = (0.0, 0.0)
    actual: float = 0.0

class IssueDetector:
    def detect(self, analysis: Dict[str, float], genre: str) -> List[Issue]:
        raise NotImplementedError


class DynamicRangeDetector(IssueDetector):

    CODE = "dynamic_range"
    TITLE = "Dynamic range outside genre preferences"

    def detect(self, analysis: Dict[str, float], genre: str) -> List[Issue]:
        value = analysis.get("dynamic_range")
        if value is None:
            return []

        cfg = load_config(genre)
        lo, hi = cfg["dynamic_range"]

        if value < lo:
            return [
                Issue(
                    code=self.CODE,
                    title=self.TITLE,
                    severity=Severity.MEDIUM,
                    message=(
                        f"Dynamic range ratio {value:.2g} is below the "
                        f"expected minimum {lo:.2g}. This often sounds flat "
                        f"and overly compressed."
                    ),
                    suggestion=(
                        "Reduce threshold on your mastering compressor or use "
                        "parallel (New York) compression to regain punch while "
                        "maintaining average level."
                    ),
                    feature="dynamic_range",
                    expected=(lo, hi),
                    actual=value,
                )
            ]
        if value > hi:
            return [
                Issue(
                    code=self.CODE,
                    title=self.TITLE,
                    severity=Severity.LOW,
                    message=(
                        f"Dynamic range ratio {value:.2g} exceeds the "
                        f"expected maximum {hi:.2g}. This may be inconsistent "
                        f"with genre-typical loudness delivery."
                    ),
                    suggestion=(
                        "Apply gentle brickwall limiting or lower the overall "
                        "gain stage after compression to better align with "
                        "reference masters in your genre."
                    ),
                    feature="dynamic_range",
                    expected=(lo, hi),
                    actual=value,
                )
            ]
        return []


class ClippingDetector(IssueDetector):

    CODE = "clipping"
    TITLE = "Clipping detected"

    def detect(self, analysis: Dict[str, float], genre: str) -> List[Issue]:
        value = analysis.get("clipping")
        if value is None or value == 0.0:
            return []

        cfg = load_config(genre)
        lo, hi = cfg["clipping"]

        if value > hi:
            return [
                Issue(
                    code=self.CODE,
                    title=self.TITLE,
                    severity=Severity.CRITICAL,
                    message=(
                        f"Clipping ratio {value:.2g} indicates inter-sample or "
                        f"sample-level distortion, which is generally unacceptable."
                    ),
                    suggestion=(
                        "Reduce output gain before the final limiter, or apply a "
                        "true-peak limiter at -1 dBTP or lower. Re-master and "
                        "verify with a true-peak meter."
                    ),
                    feature="clipping",
                    expected=(lo, hi),
                    actual=value,
                )
            ]
        return []


class LoudnessDetector(IssueDetector):
    CODE = "loudness"
    TITLE = "Loudness outside genre expectations"

    def detect(self, analysis: Dict[str, float], genre: str) -> List[Issue]:
        value = analysis.get("loudness")
        if value is None:
            return []

        cfg = load_config(genre)
        lo, hi = cfg["loudness"]

        if value < lo:
            return [
                Issue(
                    code=self.CODE,
                    title=self.TITLE,
                    severity=Severity.MEDIUM,
                    message=(
                        f"Measured loudness {value:.1f} dB is softer than the "
                        f"expected minimum {lo:.1f} dB. This can feel weak next "
                        f"to reference material."
                    ),
                    suggestion=(
                        "Raise the overall mix level or apply gentle upward "
                        "compression on the mix bus before mastering."
                    ),
                    feature="loudness",
                    expected=(lo, hi),
                    actual=value,
                )
            ]
        if value > hi:
            return [
                Issue(
                    code=self.CODE,
                    title=self.TITLE,
                    severity=Severity.HIGH,
                    message=(
                        f"Measured loudness {value:.1f} dB exceeds the "
                        f"expected maximum {hi:.1f} dB, risking distortion and "
                        f"listener fatigue."
                    ),
                    suggestion=(
                        "Apply a true-peak limiter and reduce output gain. Consider "
                        "rebalancing individual elements so they sit at healthier levels."
                    ),
                    feature="loudness",
                    expected=(lo, hi),
                    actual=value,
                )
            ]
        return []


class SpectralBalanceDetector(IssueDetector):
    CODE = "spectral_centroid"
    TITLE = "Spectral balance outside genre norm"

    def detect(self, analysis: Dict[str, float], genre: str) -> List[Issue]:
        value = analysis.get("spectral_centroid")
        if value is None:
            return []

        cfg = load_config(genre)
        lo, hi = cfg["spectral_centroid"]

        if value < lo:
            return [
                Issue(
                    code=self.CODE,
                    title=self.TITLE,
                    severity=Severity.LOW,
                    message=(
                        f"Spectral centroid {value:.0f} Hz is darker than the "
                        f"expected {lo:.0f} Hz minimum. This may lack presence "
                        f"or sparkle."
                    ),
                    suggestion=(
                        "Add high-frequency shelf EQ around 8-12 kHz or use "
                        "harmonic excitation on upper mids. Consider multiband "
                        "compression to raise the average brightness."
                    ),
                    feature="spectral_centroid",
                    expected=(lo, hi),
                    actual=value,
                )
            ]
        if value > hi:
            return [
                Issue(
                    code=self.CODE,
                    title=self.TITLE,
                    severity=Severity.LOW,
                    message=(
                        f"Spectral centroid {value:.0f} Hz is brighter than the "
                        f"expected {hi:.0f} Hz maximum. This can sound harsh."
                    ),
                    suggestion=(
                        "Apply gentle high-frequency shelving reduction around "
                        "6-10 kHz or use a de-esser/low-pass to tame sibilance."
                    ),
                    feature="spectral_centroid",
                    expected=(lo, hi),
                    actual=value,
                )
            ]
        return []

class DetectorRegistry:
    _detectors: List[IssueDetector] = []

    @classmethod
    def register(cls, detector: IssueDetector) -> None:
        cls._detectors.append(detector)

    @classmethod
    def run_all(cls, analysis: Dict[str, float], genre: str) -> List[Issue]:
        all_issues: List[Issue] = []
        for detector in cls._detectors:
            try:
                issues = detector.detect(analysis, genre)
                all_issues.extend(issues)
            except Exception as exc:
                _logger.error("Detector %s failed: %s", detector, exc)
        return sorted(
            all_issues,
            key=lambda i: Severity.ORDER.get(i.severity, 0),
            reverse=True,
        )

DetectorRegistry.register(DynamicRangeDetector())
DetectorRegistry.register(ClippingDetector())
DetectorRegistry.register(LoudnessDetector())
DetectorRegistry.register(SpectralBalanceDetector())

def analyze_issues(
    analysis: Dict[str, float], genre: str
) -> List[Issue]:
    return DetectorRegistry.run_all(analysis, genre)
