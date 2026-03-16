# Beat Maker

Generate text-prompted beats using open-source state-of-the-art music models. This repo bundles a FastAPI backend that wraps Meta's MusicGen models and a Vite + React frontend for an end-to-end local experience.

## Features
- Text + genre conditioned music generation with a consistent 12-second seed.
- Text-only prompting keeps the workflow lightweight—no file uploads required.
- Open-source stack only (`facebook/musicgen-large` by default, swappable via config).
- Modern web UI with live status, inline preview, and persistent library downloads.
- Consistent 12-second generations automatically looped twice, plus an auto-mastered variant using Pedalboard effects.

## Architecture
- **Backend**: FastAPI service (`backend/`) with
  - MusicGen loader via Hugging Face Transformers / Accelerate.
  - Automatic mastering chain (Pedalboard) and WAV/base64 serialization for frontend playback.
- **Frontend**: React + Vite app (`frontend/`) that
  - Collects user inputs and calls `POST /api/generate`.
  - Renders original + optimized variants and a persistent beat library.
  - Uses a development proxy to the backend (`localhost:8000`).
- Detailed component diagram lives in `docs/architecture.md`.

## Requirements
- Python 3.10+
- [uv](https://github.com/astral-sh/uv) (latest release) for Python dependency management
- Node.js 18+
- (Optional but recommended) GPU with CUDA/MPS. CPU works, but inference will be slow.
- Sufficient disk space to download the chosen MusicGen checkpoint (about 1.5 GB for `musicgen-small`).

## Preparation
1. **Install uv (one time)**
   ```bash
   curl -LsSf https://astral.sh/uv/install.sh | sh
   ```
   On Windows PowerShell use:
   ```powershell
   irm https://astral.sh/uv/install.ps1 | iex
   ```
2. **Set up the backend environment**
   ```bash
   cd backend
   uv sync
   ```
   This creates a `.venv` folder and installs everything defined in `pyproject.toml`.
3. **Install frontend packages**
   ```bash
   cd ../frontend
   npm install
   ```

## Running the App Locally
Open two terminals (or use background processes):

1. **Start the backend API**
   ```bash
   cd backend
   uv run uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
   ```
   The API listens on http://localhost:8000 and will download the MusicGen checkpoint on the first request.

2. **Start the frontend**
   ```bash
   cd frontend
   npm run dev
   ```
   Vite serves the UI on http://localhost:5173 and proxies `/api/*` calls to the FastAPI backend.

## Usage
1. Launch the backend and frontend as described above.
2. In the UI, pick a genre, describe your desired vibe.
3. Hit **Generate Beat**. The app responds with original + optimized WAVs (each looped twice) and metadata describing the prompt/model used.

The UI automatically refreshes the **Beat Library** section, listing every beat you have generated on this machine. Each entry exposes inline playback, downloads, and the original metadata so you can revisit ideas later.

## Configuration
- `BEATMAKER_MUSICGEN_MODEL_NAME`: Hugging Face model id (default `facebook/musicgen-large`).
- `BEATMAKER_MUSICGEN_DEVICE`: Force inference device (`cuda`, `cpu`, `mps`).
- `BEATMAKER_MAX_GENERATION_SECONDS`: Upper bound on requested duration (default 15).
- `BEATMAKER_ENABLE_MELODY_CONDITIONING`: Set to `false` to disable conditioning on uploaded tracks.
- `BEATMAKER_LOOP_REPETITIONS`: How many times to tile the generated clip before saving/responding (default 4).

Override these via environment variables or an `.env` file inside `backend/`.

The repository ships with `backend/.env` preconfigured for `facebook/musicgen-large` and forces CPU inference by default. If you have a supported GPU, set `BEATMAKER_MUSICGEN_DEVICE` to `cuda` or `mps` before starting the backend - but if you hear noise on Apple Silicon, switch it back to `cpu`.

## Data & Storage
- SQLite metadata: `backend/storage/beatmaker.db`
- Generated audio: `backend/storage/beats/<job_id>.wav`

Update `BEATMAKER_DATA_DIR` or `BEATMAKER_DATABASE_URL` to relocate these assets, or back them up to keep your beat library safe.

### Browsing the Beat Library
You can explore the persisted data with a lightweight web UI powered by `sqlite-web`:

```bash
cd backend
uv run python -m sqlite_web storage/beatmaker.db --host 0.0.0.0 --port 9000
```

Then open http://localhost:9000 to browse tables, run queries, and download data dumps.

## Roadmap Ideas
- Persistent job queue with progress polling and WebSocket updates.
- Optional post-processing (mastering, stem separation) via open-source DSP stacks.
- Model selection UI and multi-model ensemble support.

## License
This project ships only open-source dependencies. Respect the licenses of any model checkpoints you download (MusicGen is [Apache 2.0](https://huggingface.co/facebook/musicgen-small)).
