from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from fastapi.responses import JSONResponse
import uuid
from pathlib import Path
from typing import Optional

from audio_analyzer.core.io import write_temp_file, TMP_DIR
from audio_analyzer.services.fixer.engine import process_file

router = APIRouter()


def _resolve_source_path(source_path: str) -> Path:
    filename = source_path.strip().replace("\\", "/").rstrip("/").split("/")[-1]
    if not filename:
        raise HTTPException(status_code=400, detail="Invalid source_path")

    candidate = (TMP_DIR / filename).resolve()
    tmp_root = TMP_DIR.resolve()
    if tmp_root not in candidate.parents and candidate != tmp_root:
        raise HTTPException(status_code=400, detail="Invalid source_path")
    if not candidate.exists() or not candidate.is_file():
        raise HTTPException(status_code=404, detail="Source file not found")
    return candidate


@router.post("", summary="Apply auto-fix to uploaded audio", include_in_schema=False)
@router.post("/", summary="Apply auto-fix to uploaded audio")
async def fix_track(
    file: Optional[UploadFile] = File(None),
    source_path: Optional[str] = Form(None),
    genre: str = Form(""),
    aggressive: bool = Form(False),
):
    if source_path:
        in_path = str(_resolve_source_path(source_path))
    elif file is not None:
        contents = await file.read()
        if not contents:
            raise HTTPException(status_code=400, detail="Empty file")

        in_name = f"orig_{uuid.uuid4().hex}_{file.filename}"
        in_path = write_temp_file(in_name, contents)
    else:
        raise HTTPException(status_code=400, detail="Provide file or source_path")

    try:
        result = process_file(in_path, genre=genre, aggressive=aggressive)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Processing failed: {exc}")

    # recompute scoring or reuse result
    return JSONResponse(content=result)
