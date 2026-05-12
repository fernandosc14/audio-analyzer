# Audio Mix Analyzer

Audio Mix Analyzer is a web app for evaluating music masters by genre. It analyzes loudness, dynamics, spectral balance, clipping, stereo information, and detected mix issues, then returns a 0-100 score. Tracks below the quality threshold can be auto-corrected and downloaded without uploading the same file again.

## Project Structure

```text
audio-analyzer/
  backend/     FastAPI API, audio analysis, scoring, and correction engine
  frontend/    Next.js app and upload/feedback UI
```

## Backend

Run from `backend/`:

```bash
.\venv\Scripts\python.exe -m uvicorn main:app --reload
```

Main endpoints:

- `POST /api/analyze` - analyzes an uploaded audio file and returns score, metrics, issues, and a temporary `source_path`.
- `POST /api/fix` - corrects an uploaded file or an existing `source_path`.
- `GET /api/storage/{filename}` - serves generated temporary audio files.

Validation:

```bash
.\venv\Scripts\python.exe -m pytest src\audio_analyzer\tests
```

## Frontend

Run from `frontend/`:

```bash
npm install
npm run dev
```

Optional environment:

```bash
NEXT_PUBLIC_API_URL=http://127.0.0.1:8000
```

Validation:

```bash
npm run lint
npm run build
```

## Runtime Files

The backend writes uploads and corrected exports to `backend/tmp_uploads/`. These files are temporary runtime artifacts and are ignored by git.
