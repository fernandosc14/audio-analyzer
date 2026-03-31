from fastapi import APIRouter, UploadFile, File
import librosa
import tempfile
import os


from app.services.audio_analysis.lufs import compute_lufs
from app.services.audio_analysis.spectrum import compute_band_energy
from app.services.audio_analysis.dynamics import compute_dynamic_range
from app.services.audio_analysis.stereo import compute_stereo_width

from app.services.feedback import generate_feedback
from app.services.feedback_ai import generate_ai_feedback

router = APIRouter()


@router.post("/analyze")
async def analyze(file: UploadFile = File(...)):
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(file.filename)[-1]) as temp_in:
            temp_in.write(await file.read())
            temp_in.flush()
            input_path = temp_in.name

        y, sr = librosa.load(input_path, sr=None, mono=False)

        if len(y.shape) > 1:
            y_mono = librosa.to_mono(y)
        else:
            y_mono = y

        duration = len(y_mono) / sr

        loudness = compute_lufs(y_mono, sr)
        band_energy = compute_band_energy(y_mono, sr)
        dynamic_range = compute_dynamic_range(y_mono)
        stereo_width = compute_stereo_width(y)

        analysis_data = {
            "loudness_lufs": loudness,
            "low_energy": band_energy["low_energy"],
            "mid_energy": band_energy["mid_energy"],
            "high_energy": band_energy["high_energy"],
            "dynamic_range": dynamic_range,
            "stereo_width": stereo_width
        }

        feedback = generate_feedback(analysis_data)
        ai_feedback = generate_ai_feedback(analysis_data)

        try:
            os.remove(input_path)
        except Exception:
            pass

        return {
            "filename": file.filename,
            "duration_seconds": duration,
            "sample_rate": sr,
            **analysis_data,
            "feedback": feedback,
            "ai_feedback": ai_feedback
        }

    except Exception as e:
        return {"error": str(e)}
