from __future__ import annotations

import logging
import re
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
    
    for i in issues:
        try:
            if getattr(i, "code", "") == "dynamic_range":
                actual = float(getattr(i, "actual", 0) or 0)
                expected = getattr(i, "expected", None) or []
                if expected and len(expected) >= 2:
                    expected_max = float(expected[1])
                    if actual > expected_max:
                        if i.severity in ("low", "info"):
                            i.severity = "medium"
                        if actual > expected_max * 1.5:
                            i.severity = "high"
        except Exception:
            pass

    advisor = LLMAdvisor()
    genre_cfg = load_config(genre)
    suggestions_struct = advisor.generate(issues, analysis, genre_cfg)
    def _postprocess_suggestion(item: dict) -> dict:
        title = (item.get("title") or "").strip()
        text = (item.get("text") or "").strip()
        low = text.lower()

        if "dynamic" in low and "increase" in low:
            text = re.sub(r"(?i)increase", "reduce", text)

        if "clip" in low or "clipp" in low:
            if "true-peak" not in low and "true peak" not in low:
                text = text.rstrip(".") + ". Apply a true-peak limiter at -1 dBTP and reduce master gain where needed."

        if "loud" in low and "-3.5" not in text and "-3.50" not in text:
            text = text.rstrip(".") + " Aim for -3.5 dB or lower to meet genre expectations."

        try:
            tempo_val = float(analysis.get("tempo", 0) or 0)
            tempo_range = genre_cfg.get("tempo") if isinstance(genre_cfg, dict) else None
            if tempo_range and isinstance(tempo_range, (list, tuple)) and len(tempo_range) == 2:
                min_t, max_t = tempo_range
                if tempo_val > 0 and tempo_val < min_t * 0.6:
                    if "half" not in low and "double" not in low:
                        text = text.rstrip(".") + " Note: detected tempo may be half-time—consider doubling the BPM if appropriate."
        except Exception:
            pass

        return {"title": title, "text": text}

    suggestions_struct = [(_postprocess_suggestion(s) if isinstance(s, dict) else s) for s in suggestions_struct]
    suggestions_texts: List[str] = []
    for s in suggestions_struct:
        if isinstance(s, dict):
            t = s.get("title") or ""
            body = s.get("text") or ""
            suggestions_texts.append(f"{t}: {body}" if t else body)
        else:
            suggestions_texts.append(str(s))

    rounded_metrics: Dict[str, Any] = {}
    for k, v in ({**(component_breakdown or {}), **(analysis or {})}).items():
        try:
            if isinstance(v, (float, int)) and not isinstance(v, bool):
                rounded_metrics[k] = round(float(v), 2)
            else:
                rounded_metrics[k] = v
        except Exception:
            rounded_metrics[k] = v

    payload = {
        "genre": genre,
        "score": total_score,
        "features": analysis,
        "score_breakdown": component_breakdown,
        "issues": _summarise_issues(issues),
        "ai_suggestions": suggestions_struct,
        "suggestions": suggestions_texts,
        "ai_feedback": suggestions_texts,
        "metrics": rounded_metrics,
        "summary": _compose_summary(total_score, issues),
    }
    _logger.debug("Feedback payload constructed: %s", payload)
    return payload

def load_config(genre: str):
    from genre_adapters.genre_configs import load_config as _lc
    return _lc(genre)
