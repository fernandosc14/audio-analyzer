from pathlib import Path
import soundfile as sf
try:
    import ffmpeg
except Exception:
    ffmpeg = None

def save_wav(path: str, y, sr: int):
    if getattr(y, "ndim", 0) == 2 and y.shape[0] <= 2 < y.shape[1]:
        y = y.T
    sf.write(path, y, sr)


def export_mp3(wav_path: str, bitrate: str = "192k") -> str:
    """Try to export mp3 using ffmpeg-python if available; otherwise return wav path."""
    if ffmpeg is None:
        return wav_path
    mp3_path = str(Path(wav_path).with_suffix(".mp3"))
    try:
        stream = ffmpeg.input(wav_path)
        stream = ffmpeg.output(stream, mp3_path, audio_bitrate=bitrate)
        ffmpeg.run(stream, capture_stdout=True, capture_stderr=True, overwrite_output=True)
        return mp3_path
    except Exception:
        return wav_path
