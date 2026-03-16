import json
import logging
from pathlib import Path
from uuid import uuid4

import numpy as np
from fastapi import APIRouter, Depends, Form, HTTPException
from sqlmodel import Session

from app.core.config import Settings, get_settings
from app.db import get_session
from app.models import Beat
from app.schemas import GenerationPayload, GenerationResponse
from app.services.generator import get_generator
from app.utils.audio import (
    apply_mastering_chain,
    audio_to_wav_bytes,
    compose_prompt,
    encode_audio_base64,
)

VALID_GENRES = {"hip hop", "trap", "lofi", "pop", "rock", "metal", "edm", "classical", "jazz"}

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api")


@router.post("/generate", response_model=GenerationResponse)
async def generate_beat(
    genre: str = Form(..., description="Target genre for the generated beat.", max_length=100),
    prompt: str = Form("", description="Optional freeform description or vibe.", max_length=500),
    settings: Settings = Depends(get_settings),
    session: Session = Depends(get_session),
):
    genre = genre.strip().lower()
    if genre not in VALID_GENRES:
        raise HTTPException(status_code=422, detail=f"Invalid genre. Must be one of: {', '.join(sorted(VALID_GENRES))}")

    job_id = str(uuid4())
    warnings: list[str] = []
    logger.info("Received generation request %s", job_id)
    generator = get_generator(settings)

    final_prompt = compose_prompt(prompt or "Original beat", genre)
    duration_seconds = settings.base_generation_seconds
    logger.info("Prompt for job %s: %s", job_id, final_prompt)

    try:
        audio, sample_rate = generator.generate(
            prompt=final_prompt,
            duration_seconds=duration_seconds,
        )
    except (RuntimeError, ValueError, OSError) as exc:
        logger.exception("Generation failed for job %s", job_id)
        raise HTTPException(status_code=500, detail="Generation failed") from exc

    loop_count = max(1, settings.loop_repetitions)
    if loop_count > 8:
        loop_count = 8
    if loop_count > 1:
        audio = np.concatenate([audio] * loop_count, axis=0)

    audio_bytes = audio_to_wav_bytes(audio, sample_rate)
    audio_b64 = encode_audio_base64(audio_bytes)

    optimized_audio = apply_mastering_chain(audio, sample_rate)
    optimized_audio_bytes = audio_to_wav_bytes(optimized_audio, sample_rate)
    optimized_audio_b64 = encode_audio_base64(optimized_audio_bytes)

    storage_root = Path(settings.data_dir)
    beats_dir = storage_root / "beats"
    beats_dir.mkdir(parents=True, exist_ok=True)
    audio_filename = f"{job_id}.wav"
    audio_path = beats_dir / audio_filename
    audio_path.write_bytes(audio_bytes)

    optimized_filename = f"{job_id}_master.wav"
    optimized_path = beats_dir / optimized_filename
    optimized_path.write_bytes(optimized_audio_bytes)

    total_duration_seconds = duration_seconds * loop_count

    payload = GenerationPayload(
        prompt=final_prompt,
        genre=genre,
        duration_seconds=total_duration_seconds,
        model_name=settings.musicgen_model_name,
        loop_count=loop_count,
    )

    beat = Beat(
        job_id=job_id,
        prompt=payload.prompt,
        genre=payload.genre,
        duration_seconds=payload.duration_seconds,
        model_name=payload.model_name,
        use_melody_conditioning=False,
        loop_count=payload.loop_count,
        descriptors_json="[]",
        warnings_json=json.dumps(warnings),
        audio_format="wav",
        audio_path=audio_path.as_posix(),
        optimized_audio_path=optimized_path.as_posix(),
        sample_rate=sample_rate,
    )
    session.add(beat)
    session.commit()
    session.refresh(beat)

    logger.info("Completed job %s", job_id)

    return GenerationResponse(
        job_id=job_id,
        audio_format="wav",
        audio_b64=audio_b64,
        optimized_audio_format="wav",
        optimized_audio_b64=optimized_audio_b64,
        sample_rate=sample_rate,
        metadata=payload,
        warnings=warnings,
        library_entry_id=beat.id,
    )
