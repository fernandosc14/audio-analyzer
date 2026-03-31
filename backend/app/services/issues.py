def detect_issues(data):
    issues = []

    if data["loudness_lufs"] > -6:
        issues.append({
            "type": "loudness",
            "severity": "high",
            "message": "Mix too compressed / loud"
        })

    if data["dynamic_range"] < 0.5:
        issues.append({
            "type": "dynamics",
            "severity": "medium",
            "message": "Low dynamic"
        })
    
    if data["low_energy"] > data["mid_energy"] * 1.5:
        issues.append({
            "type": "low_end",
            "severity": "medium",
            "message": "Excessive low end"
        })

    if data.get("clipping"):
        issues.append({
            "type": "clipping",
            "severity": "high",
            "message": "Clipping detected in the master"
        })

    return issues
