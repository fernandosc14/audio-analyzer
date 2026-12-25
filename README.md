![Audio Mix Analyzer — Next.js, TypeScript, FastAPI, Python and Docker](docs/mix.svg)

Upload a track, choose its genre and see where the mix falls outside typical ranges for loudness, dynamics and tonal balance. Check for clipping and stereo issues, then compare the original with a corrected WAV.

[Run locally](#quick-start) · [API example](#api-example) · [Scoring logic](backend/src/audio_analyzer/services/scoring.py) · [Tests](backend/src/audio_analyzer/tests)

## How the score works

The Python analyzer starts at **100** and subtracts points for detected issues and measurements outside the selected genre’s target ranges. For example, clipping costs 25 points. If that’s the only penalty, the mix scores **75/100**.

Use the score to decide what to listen for. The results page shows the original and corrected scores side by side so you can compare the changes by ear.

## Behind the scenes

**One upload, two operations.** The [FastAPI analysis endpoint](backend/src/audio_analyzer/api/v1/endpoints/analyse.py) returns a temporary `source_path`. The Next.js client can send that path to the [correction endpoint](backend/src/audio_analyzer/api/v1/endpoints/fix.py) instead of uploading the same track twice.

**Optional AI feedback.** The [suggestion service](backend/src/audio_analyzer/services/suggestions.py) uses Groq to explain detected issues when configured. If the key is missing or the request fails, built-in rules provide feedback. The score stays independent of the model.

## Quick start

Run both services locally with Docker Compose. You can analyze and correct a mix without an AI API key.

```bash
git clone https://github.com/fernandosc14/audio-analyzer.git
cd audio-analyzer
cp .env.example backend/.env
docker compose up --build
```

Open [the app](http://localhost:3000) or explore the [interactive API docs](http://localhost:8000/docs). The default Compose upload limit is **10 MB**.

For local rule-based feedback, set `AI_SUGGESTIONS_ENABLED=false` in `backend/.env` before starting. To enable Groq, set it to `true` and provide `GROQ_API_KEY` in the same file. Keep the key out of version control.

## API example

Replace `./mix.wav` with the path to your own audio file.

```bash
curl -F "file=@./mix.wav" -F "genre=eletronica" http://localhost:8000/api/analyze/
```

The response includes the score, metrics, issues, suggestions, their source (`rules` or `groq`) and the temporary path to the upload. See the [API flow tests](backend/src/audio_analyzer/tests/test_api_flow.py) for a complete analysis, correction and download example.

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | `/api/health/` | Check service availability |
| POST | `/api/analyze/` | Analyze a file for a selected genre |
| POST | `/api/fix/` | Process a file or reuse a temporary source path |
| GET | `/api/storage/{filename}` | Download a stored file |

## Development

The Docker images use Python 3.11 and Node.js 20. For local development, start each service in a separate terminal from the repository root.

**Backend** · Activate a Python virtual environment first.

```bash
cd backend
python -m pip install -r requirements.txt
python -m uvicorn main:app --reload
```

**Frontend**

```bash
cd frontend
npm ci
npm run dev
```

Set `NEXT_PUBLIC_API_URL` before building the frontend if the API runs on a different host. Compose mounts temporary audio files in `./tmp_uploads`. The backend checks for expired files on startup.

## Checks

Run from the repository root after installing both sets of dependencies.

```bash
(cd backend && python -m pytest src/audio_analyzer/tests)
(cd frontend && npm run lint && npm run build)
```

The backend suite covers scoring, suggestions, temporary file cleanup and the upload-to-download flow.

## Contributing

[Open an issue](https://github.com/fernandosc14/audio-analyzer/issues) to discuss a change. Include relevant tests and a short description with your pull request.
