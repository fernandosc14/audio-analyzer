from pathlib import Path
from typing import Union
import os
import time

from audio_analyzer.config import Settings

env_path = os.environ.get("AUDIO_TMP_DIR")
if env_path:
    TMP_DIR = Path(env_path)
else:
    TMP_DIR = Path(__file__).resolve().parents[3] / "tmp_uploads"

TMP_DIR.mkdir(parents=True, exist_ok=True)


def cleanup_temp_files(max_age_hours: int | None = None, base_dir: Path | None = None) -> int:
    settings = Settings()
    ttl_hours = settings.tmp_file_ttl_hours if max_age_hours is None else max_age_hours
    if ttl_hours <= 0:
        return 0

    root = (base_dir or TMP_DIR).resolve()
    root.mkdir(parents=True, exist_ok=True)

    cutoff = time.time() - (ttl_hours * 60 * 60)
    removed = 0
    for path in root.iterdir():
        if not path.is_file():
            continue
        if path.stat().st_mtime >= cutoff:
            continue
        try:
            path.unlink()
            removed += 1
        except OSError:
            continue
    return removed


def write_temp_file(name: str, data: Union[bytes, bytearray]) -> str:
    cleanup_temp_files()
    dest = TMP_DIR / name
    with open(dest, "wb") as fh:
        fh.write(data)
    return str(dest)
