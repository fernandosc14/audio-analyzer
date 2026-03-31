from transformers import AutoTokenizer, AutoModelForSeq2SeqLM

tokenizer = AutoTokenizer.from_pretrained("google/flan-t5-large")
model = AutoModelForSeq2SeqLM.from_pretrained("google/flan-t5-large")

def generate_ai_feedback(data):
    prompt = (
        "You are an expert in audio mixing and mastering. "
        "Given these mix metrics: "
        f"LUFS: {data['loudness_lufs']}, "
        f"Low: {data['low_energy']}, "
        f"Mid: {data['mid_energy']}, "
        f"High: {data['high_energy']}, "
        f"Dynamic range: {data['dynamic_range']}, "
        f"Stereo width: {data['stereo_width']}. "
        "Based on these, give exactly 3 practical tips to improve the audio mix. "
        "Each tip must be a short, actionable sentence focused on mixing or mastering, not on recording or microphone choice. "
        "Return only the tips, one per line.\n"
        "\n"
        "Example 1:\n"
        "- Use a high-pass filter to clean up low-end rumble.\n"
        "- Add gentle compression to glue the mix together.\n"
        "- Widen the stereo image with subtle panning.\n"
        "\n"
        "Example 2:\n"
        "- Reduce harsh frequencies in the mids with EQ.\n"
        "- Automate reverb to add movement and space.\n"
        "- Check your mix in mono to ensure balance.\n"
        "\n"
        "Now, here are the tips for this mix:"
    )
    inputs = tokenizer(prompt, return_tensors="pt")
    outputs = model.generate(**inputs, max_new_tokens=100)
    feedback = tokenizer.decode(outputs[0], skip_special_tokens=True).strip()

    if not feedback or feedback.replace('-', '').replace('\n', '').strip() == '':
        return (
            "- Try adjusting the EQ to balance frequencies.\n"
            "- Use compression to control dynamics.\n"
            "- Enhance stereo width for a fuller sound."
        )
    if all(line.strip().startswith('-') and set(line.strip()) == {'-'} for line in feedback.splitlines() if line.strip()):
        return (
            "- Try adjusting the EQ to balance frequencies.\n"
            "- Use compression to control dynamics.\n"
            "- Enhance stereo width for a fuller sound."
        )

    lines = [l.strip() for l in feedback.split('\n') if l.strip()]
    if len(lines) < 2:
        lines = [s.strip() for s in feedback.replace(';', '.').split('.') if s.strip()]
    while len(lines) < 3:
        lines.append(["Try adjusting the EQ to balance frequencies.", "Use compression to control dynamics.", "Enhance stereo width for a fuller sound."][len(lines)])
    lines = lines[:3]
    return '\n'.join(f"- {l.lstrip('-').strip()}" for l in lines)
