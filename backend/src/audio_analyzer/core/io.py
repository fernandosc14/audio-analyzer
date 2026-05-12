from pathlib import Path
from typing import Union
import os

env_path = os.environ.get("AUDIO_TMP_DIR")
if env_path:
    TMP_DIR = Path(env_path)
else:
    TMP_DIR = Path(__file__).resolve().parents[3] / "tmp_uploads"

TMP_DIR.mkdir(parents=True, exist_ok=True)

def write_temp_file(name: str, data: Union[bytes, bytearray]) -> str:
    dest = TMP_DIR / name
    with open(dest, "wb") as fh:
        fh.write(data)
    return str(dest)
