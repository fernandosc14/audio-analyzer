def generate_feedback(data):
    feedback = []

    lufs = data["loudness_lufs"]
    low = data["low_energy"]
    mid = data["mid_energy"]
    high = data["high_energy"]
    dynamic_range = data["dynamic_range"]
    stereo_width = data["stereo_width"]

    # Loudness
    if lufs > -6:
        feedback.append("The mix is too loud, which may indicate over-compression.")
    elif lufs < -14:
        feedback.append("The mix is too quiet and may need additional gain.")

    # Frequencies
    if low > mid * 1.5:
        feedback.append("Excessive bass frequencies may cause muddiness in the mix.")
    elif high < mid * 0.5:
        feedback.append("There is a lack of high frequencies, which may make the mix sound muffled.")

    # Dynamics
    if dynamic_range < 0.05:
        feedback.append("The mix lacks dynamic range and may be overly compressed.")

    # Stereo
    if stereo_width < 0.01:
        feedback.append("The mix is very mono; consider widening the stereo image.")
    elif stereo_width > 0.3:
        feedback.append("The stereo image is very wide, which can lead to phase issues.")

    # Fallback
    if not feedback:
        feedback.append("The mix is well balanced overall, with no obvious issues detected.")

    return feedback