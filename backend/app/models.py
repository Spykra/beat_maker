from datetime import datetime

from sqlmodel import Field, SQLModel


class Beat(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    job_id: str = Field(index=True, unique=True)
    prompt: str
    genre: str
    duration_seconds: int
    model_name: str
    use_melody_conditioning: bool
    loop_count: int = Field(default=1)
    descriptors_json: str
    warnings_json: str
    audio_format: str
    audio_path: str
    optimized_audio_path: str | None = None
    sample_rate: int
    created_at: datetime = Field(default_factory=datetime.utcnow, index=True)
