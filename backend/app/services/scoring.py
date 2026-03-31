def compute_score(data):
    score = 10

    # clipping
    if data.get("clipping"):
        score -= 3

    # loudness
    if data["loudness_lufs"] > -6:
        score -= 2

    # low end
    if data["low_energy"] > data["mid_energy"] * 1.5:
        score -= 1

    # dinâmica
    if data["dynamic_range"] < 0.05:
        score -= 2

    return max(score, 0)

def get_score_label(score):
    if score >= 8:
        return "Good"
    elif score >= 5:
        return "Needs Improvement"
    else:
        return "Poor" 
