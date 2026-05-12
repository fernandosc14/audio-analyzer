from typing import Dict, Any, List


def detect_issues(analysis: Dict[str, Any]) -> List[Dict[str, Any]]:
    issues = []

    # Clipping
    if analysis.get("clipping"):
        issues.append({"type": "clipping", "severity": "high", "message": "Clipping detected"})

    # Excessive bass
    if analysis.get("excessive_bass"):
        issues.append({"type": "excessive_bass", "severity": "medium", "message": "Excessive low-end energy"})

    # Muddy mids
    if analysis.get("muddy_mids"):
        issues.append({"type": "muddy_mids", "severity": "medium", "message": "Muddy midrange detected"})

    # Harsh highs or weak highs
    if analysis.get("harsh_highs"):
        issues.append({"type": "harsh_highs", "severity": "medium", "message": "Harsh high frequencies detected"})
    if analysis.get("weak_highs"):
        issues.append({"type": "weak_highs", "severity": "low", "message": "High frequencies are weak"})

    # Dynamics
    if analysis.get("over_compressed"):
        issues.append({"type": "over_compressed", "severity": "high", "message": "Possible over-compression (low dynamic range)"})

    # Stereo / phase
    if analysis.get("phase_issue"):
        issues.append({"type": "phase_issue", "severity": "high", "message": "Phase correlation indicates potential phase issues"})
    elif analysis.get("is_mono_like"):
        issues.append({"type": "mono_like", "severity": "low", "message": "Mix is very mono-like"})

    return issues
