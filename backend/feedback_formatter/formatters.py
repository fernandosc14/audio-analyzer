from __future__ import annotations

import logging
from typing import Dict, List, Any

from scoring_engine.scoring import score_features
from issue_detector.detectors import analyze_issues, Issue
from suggestion_engine.llm_advisor import LLMAdvisor

_logger = logging.getLogger(__name__)


def _summarise_issues(issues: List[Issue]) -> List[Dict[str, Any]]:
    severity_order = {"critical": 5, "high": 4, "medium": 3, "low": 2, "info": 1}

    sorted_issues = sorted(issues, key=lambda i: severity_order.get(i.severity, 0), reverse=True)
    if not sorted_issues:
        return []

    top_severity_value = severity_order.get(sorted_issues[0].severity, 0)

    if top_severity_value <= severity_order.get("low"):
        chosen = sorted_issues[:1]
    else:
        chosen = sorted_issues[:5]

    result: List[Dict[str, Any]] = []
    for i in chosen:
        result.append(
            {
                "code": i.code,
                "title": i.title,
                "severity": i.severity,
                "message": i.message,
                "suggestion": i.suggestion,
                "feature": i.feature,
                "actual": i.actual,
                "expected_range": i.expected,
            }
        )
    return result


def _compose_summary(score: float, issues: List[Issue]) -> str:
    if not issues:
        return (
            f"Great job! Your track scored {score:.0f}/100 and meets the "
            "genre's technical expectations."
        )

    severity_order = {"critical": 5, "high": 4, "medium": 3, "low": 2, "info": 1}
    top = max(issues, key=lambda i: severity_order.get(i.severity, 0))
    return (
        f"Your track scored {score:.0f}/100. The most significant issue is "
        f"{top.title.lower()} ({top.severity}): {top.message}"
    )


def format_feedback(
    y: Any,
    sr: int,
    genre: str,
) -> Dict[str, Any]:
    from feature_extractor.features import AudioAnalyzer

    analysis = AudioAnalyzer.analyze(y, sr)

    total_score, component_breakdown = score_features(analysis, genre)

    issues = analyze_issues(analysis, genre)

    advisor = LLMAdvisor()
    genre_cfg = load_config(genre)
    suggestions_struct = advisor.generate(issues, analysis, genre_cfg)
    suggestions_texts: List[str] = []
    for s in suggestions_struct:
        if isinstance(s, dict):
            t = s.get("title") or ""
            body = s.get("text") or ""
            suggestions_texts.append(f"{t}: {body}" if t else body)
        else:
            suggestions_texts.append(str(s))

    payload = {
        "genre": genre,
        "score": total_score,
        "features": analysis,
        "score_breakdown": component_breakdown,
        "issues": _summarise_issues(issues),
        "ai_suggestions": suggestions_struct,
        "suggestions": suggestions_texts,
        "ai_feedback": suggestions_texts,
        "metrics": {**(component_breakdown or {}), **(analysis or {})},
        "summary": _compose_summary(total_score, issues),
    }
    _logger.debug("Feedback payload constructed: %s", payload)
    return payload

def load_config(genre: str):
    from genre_adapters.genre_configs import load_config as _lc
    return _lc(genre)
