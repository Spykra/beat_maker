import json
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlmodel import Session, select

from app.db import get_session
from app.models import Beat
from app.schemas import BeatRecord, GenerationPayload

router = APIRouter(prefix="/api")


@router.get("/beats", response_model=list[BeatRecord])
def list_beats(
    session: Session = Depends(get_session),
) -> list[BeatRecord]:
    beats = session.exec(select(Beat).order_by(Beat.created_at.desc())).all()
    records: list[BeatRecord] = []
    for beat in beats:
        payload = GenerationPayload(
            prompt=beat.prompt,
            genre=beat.genre,
            duration_seconds=beat.duration_seconds,
            model_name=beat.model_name,
            loop_count=beat.loop_count,
        )
        warnings = json.loads(beat.warnings_json or "[]")
        audio_url = f"/api/beats/{beat.id}/audio"
        optimized_url = f"/api/beats/{beat.id}/audio/optimized" if beat.optimized_audio_path else None
        records.append(
            BeatRecord(
                id=beat.id,
                job_id=beat.job_id,
                created_at=beat.created_at,
                audio_format=beat.audio_format,
                sample_rate=beat.sample_rate,
                metadata=payload,
                warnings=warnings,
                audio_url=audio_url,
                optimized_audio_url=optimized_url,
            )
        )
    return records


@router.get("/beats/{beat_id}/audio")
def stream_beat(
    beat_id: int,
    session: Session = Depends(get_session),
):
    beat = session.get(Beat, beat_id)
    if beat is None:
        raise HTTPException(status_code=404, detail="Beat not found")

    file_path = Path(beat.audio_path)
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Audio file missing")

    return FileResponse(
        path=file_path,
        media_type="audio/wav",
        filename=file_path.name,
    )


@router.get("/beats/{beat_id}/audio/optimized")
def stream_optimized_beat(
    beat_id: int,
    session: Session = Depends(get_session),
):
    beat = session.get(Beat, beat_id)
    if beat is None or not beat.optimized_audio_path:
        raise HTTPException(status_code=404, detail="Optimized audio not found")

    file_path = Path(beat.optimized_audio_path)
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Audio file missing")

    return FileResponse(
        path=file_path,
        media_type="audio/wav",
        filename=file_path.name,
    )
