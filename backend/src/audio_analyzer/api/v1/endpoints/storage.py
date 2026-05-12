from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from pathlib import Path
from audio_analyzer.core.io import TMP_DIR

router = APIRouter()


@router.get("/storage/{filename}")
async def get_storage_file(filename: str):
    # Try multiple candidate locations to be robust to different TMP_DIR resolutions
    candidates = [Path(TMP_DIR), Path(__file__).resolve().parents[3] / "tmp_uploads", Path.cwd() / "tmp_uploads"]
    tried = []
    for base in candidates:
        fp = base / filename
        tried.append(str(fp))
        if fp.exists() and fp.is_file():
            return FileResponse(path=str(fp), filename=filename, media_type="application/octet-stream")

    # Not found in any candidate
    raise HTTPException(status_code=404, detail={"message": "File not found", "tried": tried})
