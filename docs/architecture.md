# Beat Maker Architecture

## Goals
- Generate new beats from text prompts, song titles, or uploaded audio.
- Allow genre-specific guidance (hip hop, metal, classical, pop, etc.).
- Rely entirely on open-source, state-of-the-art (SOTA) tooling that is free to use.
- Provide a full-stack experience (frontend + backend) suitable for local deployment.

## High-Level Components
1. **Frontend (React + Vite)**
   - Allows genre selection and optional prompt refinement.
   - Presents generation status, dual audio variants, and a persistent beat library.
2. **Backend (FastAPI)**
   - Accepts generation requests, orchestrates preprocessing, runs the model, and returns audio.
   - Applies an automatic mastering chain and persists both variants in SQLite/disk for future playback.
3. **Model Runtime**
   - Wraps open-source SOTA models:
     - `facebook/musicgen-large` (default) via Hugging Face Transformers for text-to-music.
     - Optional swap to other AudioCraft checkpoints (`musicgen-medium`, `musicgen-melody`, `musicgen-stereo`) or Stability AI `stable-audio-open`.
   - Converts generated audio tensors to WAV and prepares variants for playback.

## Data Flow
1. User selects genre and optionally enters a descriptive prompt.
2. Frontend posts metadata to `POST /api/generate`.
3. Backend composes a text prompt and loads/warms MusicGen to generate the base clip.
5. The generated clip is fixed at 12 seconds and looped a configurable number of times (default 2) to extend playback without extra inference.
6. A mastering chain (high-pass, compression, reverb, limiting) produces an optimized variant alongside the original.
7. Both variants are converted to WAV/base64 and returned in the response.
8. Backend writes `storage/beats/<job_id>.wav` and `storage/beats/<job_id>_master.wav`, recording metadata (including loop count) in SQLite.
9. Frontend renders players for both versions, exposes downloads, and refreshes the persistent library view.

## Rationale & SOTA Justification
- **Music Generation**: Meta's MusicGen remains among the top open-source music LMs; the large variant offers richer texture while staying self-hostable. Users can swap checkpoints via configuration.
- **Feature Extraction**: For text-only prompting, minimal preprocessing keeps latency low while still allowing future expansion to audio-guided cues if desired.
- **Serving**: FastAPI offers async support, built-in validation, simple streaming of large payloads, and clean integration with SQLModel for persistence.
- **Frontend**: Vite + React + TypeScript provide a modern development experience and make it easy to scale the UI.

## Non-Goals / Future Work
- Cloud deployment scripts (focus is on local install).
- Advanced mixing/post-processing (placeholder hook is provided for custom DSP chains).
- Distributed job queues or multi-user authentication (current design targets single-user local workflows).
