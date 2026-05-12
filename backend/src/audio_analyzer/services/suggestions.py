from __future__ import annotations

import json
import logging
from typing import Any, Dict, List, Tuple

import httpx

from audio_analyzer.config import Settings

_logger = logging.getLogger(__name__)


Suggestion = Dict[str, str]


_ALLOWED_CATEGORIES_BY_ISSUE = {
    "clipping": {"clipping", "headroom", "limiting"},
    "excessive_bass": {"bass"},
    "muddy_mids": {"mids"},
    "harsh_highs": {"highs"},
    "weak_highs": {"highs"},
    "over_compressed": {"dynamics", "compression"},
    "phase_issue": {"stereo", "phase"},
    "mono_like": {"stereo"},
}


_RULE_SUGGESTIONS = {
    "clipping": {
        "title": "Tame clipping",
        "text": "Lower the pre-limiter or master input gain by 2-3 dB, then catch remaining peaks with a transparent limiter.",
        "category": "clipping",
    },
    "excessive_bass": {
        "title": "Tighten low end",
        "text": "Reduce the 60-120Hz area with a gentle cut and check the kick/bass balance.",
        "category": "bass",
    },
    "muddy_mids": {
        "title": "Clean low mids",
        "text": "Cut a small amount around 250-500Hz to reduce boxiness and improve separation.",
        "category": "mids",
    },
    "harsh_highs": {
        "title": "Soften harshness",
        "text": "Use a narrow cut or dynamic EQ around the harsh upper-mid range before adding brightness.",
        "category": "highs",
    },
    "weak_highs": {
        "title": "Restore air",
        "text": "After fixing clipping, apply a gentle high-shelf or broad boost around 6-10 kHz and check for harshness.",
        "category": "highs",
    },
    "over_compressed": {
        "title": "Recover dynamics",
        "text": "Use less compression, a slower attack, or more parallel blend to preserve punch.",
        "category": "dynamics",
    },
    "phase_issue": {
        "title": "Check phase",
        "text": "Review stereo phase, especially widened elements, and collapse to mono to find cancellations.",
        "category": "phase",
    },
    "mono_like": {
        "title": "Add stereo interest",
        "text": "Widen selected ambience or supporting elements while keeping kick, bass, and lead centered.",
        "category": "stereo",
    },
}


def _allowed_categories(issues: List[Dict[str, Any]]) -> set[str]:
    allowed: set[str] = set()
    for issue in issues:
        allowed.update(_ALLOWED_CATEGORIES_BY_ISSUE.get(str(issue.get("type", "")), set()))
    return allowed


def rule_based_suggestions(issues: List[Dict[str, Any]]) -> List[Suggestion]:
    suggestions: List[Suggestion] = []
    for issue in issues:
        suggestion = _RULE_SUGGESTIONS.get(str(issue.get("type", "")))
        if suggestion:
            suggestions.append(suggestion)
        elif issue.get("message"):
            suggestions.append({"title": "Review issue", "text": str(issue["message"]), "category": "general"})
    return suggestions


def build_prompt(
    analysis: Dict[str, Any],
    genre: str,
    score: int,
    issues: List[Dict[str, Any]],
) -> str:
    relevant_metrics = {
        "integrated_lufs": analysis.get("integrated_lufs"),
        "true_peak_dbfs": analysis.get("true_peak_dbfs"),
        "peak_dbfs": analysis.get("peak_dbfs"),
        "dynamic_range_db": analysis.get("dynamic_range_db"),
        "spectral_centroid": analysis.get("spectral_centroid"),
        "tempo": analysis.get("tempo"),
        "stereo_width": analysis.get("stereo_width"),
        "phase_correlation": analysis.get("phase_correlation"),
        "energy_sub": analysis.get("energy_sub"),
        "energy_bass": analysis.get("energy_bass"),
        "energy_low_mid": analysis.get("energy_low_mid"),
        "energy_high_mid": analysis.get("energy_high_mid"),
        "energy_high": analysis.get("energy_high"),
    }
    payload = {
        "genre": genre,
        "score": score,
        "issues": issues,
        "metrics": relevant_metrics,
    }
    return (
        "You are a senior mixing and mastering engineer. Based on the JSON audio "
        "analysis below, return only suggestions that directly address the listed "
        "issues. Do not invent problems that are not in the issues list. Only talk "
        "about stereo if phase_issue or mono_like is listed. Only talk about bass "
        "if excessive_bass is listed. Only talk about mids if muddy_mids is listed. "
        "Only talk about high frequencies if harsh_highs or weak_highs is listed. "
        "Only talk about compression/dynamics if over_compressed is listed. If "
        "clipping is listed, you may include headroom/limiting advice. Return 1 to "
        "4 practical suggestions. Be specific, use realistic mix/mastering wording, "
        "and keep each suggestion short. Prefer practical phrasing such as lowering "
        "pre-limiter/master input gain before limiting, or applying a gentle "
        "high-shelf/broad boost around 6-10 kHz after clipping is controlled. "
        "Return only valid JSON with this shape: "
        "{\"suggestions\":[{\"title\":\"...\",\"text\":\"...\",\"category\":\"clipping|headroom|limiting|bass|mids|highs|dynamics|compression|phase|stereo\"}]}.\n\n"
        f"{json.dumps(payload, ensure_ascii=False)}"
    )


def _parse_suggestions(content: str) -> List[Suggestion]:
    data = json.loads(content)
    raw_suggestions = data.get("suggestions", [])
    suggestions: List[Suggestion] = []
    for item in raw_suggestions:
        if not isinstance(item, dict):
            continue
        title = str(item.get("title", "")).strip()
        text = str(item.get("text", "")).strip()
        category = str(item.get("category", "")).strip().lower()
        if title and text:
            suggestions.append({"title": title[:120], "text": text[:500], "category": category})
    return suggestions[:5]


def filter_suggestions_for_issues(
    suggestions: List[Suggestion],
    issues: List[Dict[str, Any]],
) -> List[Suggestion]:
    allowed = _allowed_categories(issues)
    if not allowed:
        return []

    filtered: List[Suggestion] = []
    seen_categories: set[str] = set()
    for suggestion in suggestions:
        category = suggestion.get("category", "").lower()
        if category not in allowed:
            continue
        if category in seen_categories and len(filtered) >= len(allowed):
            continue
        filtered.append(suggestion)
        seen_categories.add(category)
    return filtered[:4]


def groq_suggestions(
    analysis: Dict[str, Any],
    genre: str,
    score: int,
    issues: List[Dict[str, Any]],
    settings: Settings,
) -> List[Suggestion]:
    if not settings.groq_api_key:
        return []

    body = {
        "model": settings.groq_model,
        "messages": [
            {
                "role": "system",
                "content": "Return concise JSON only. Do not include markdown.",
            },
            {
                "role": "user",
                "content": build_prompt(analysis, genre, score, issues),
            },
        ],
        "temperature": 0.35,
        "max_tokens": 700,
        "response_format": {"type": "json_object"},
    }
    response = httpx.post(
        f"{settings.groq_base_url.rstrip('/')}/chat/completions",
        json=body,
        headers={
            "Authorization": f"Bearer {settings.groq_api_key}",
        },
        timeout=15,
    )
    response.raise_for_status()

    response_payload = response.json()
    content = response_payload["choices"][0]["message"]["content"]
    return _parse_suggestions(content)


def generate_suggestions(
    analysis: Dict[str, Any],
    genre: str,
    score: int,
    issues: List[Dict[str, Any]],
    settings: Settings | None = None,
) -> Tuple[List[Suggestion], str]:
    settings = settings or Settings()
    fallback = rule_based_suggestions(issues)

    if not settings.ai_suggestions_enabled:
        return fallback, "rules"

    try:
        suggestions = groq_suggestions(analysis, genre, score, issues, settings)
        filtered = filter_suggestions_for_issues(suggestions, issues)
        if filtered:
            return filtered, "groq"
    except (httpx.HTTPError, TimeoutError, KeyError, ValueError, json.JSONDecodeError) as exc:
        _logger.warning("Groq suggestions failed; using rule fallback: %s", exc)

    return fallback, "rules"
