from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class GenerationPayload(BaseModel):
    prompt: str
    genre: str
    duration_seconds: int
    model_name: str
    loop_count: int = 1


class GenerationStatus(BaseModel):
    job_id: str
    status: Literal["pending", "running", "completed", "failed"]
    detail: str | None = None


class GenerationResponse(BaseModel):
    job_id: str
    audio_format: str
    audio_b64: str
    optimized_audio_format: str
    optimized_audio_b64: str
    sample_rate: int
    metadata: GenerationPayload
    warnings: list[str] = Field(default_factory=list)
    library_entry_id: int


class HealthStatus(BaseModel):
    status: Literal["ok"]
    model_name: str
    device: str


class BeatRecord(BaseModel):
    id: int
    job_id: str
    created_at: datetime
    audio_format: str
    sample_rate: int
    metadata: GenerationPayload
    warnings: list[str] = Field(default_factory=list)
    audio_url: str
    optimized_audio_url: str | None = None
