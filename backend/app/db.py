from __future__ import annotations

from collections.abc import Generator

from sqlalchemy import Engine, text
from sqlmodel import Session, SQLModel, create_engine

from app.core.config import get_settings

_engine: Engine | None = None


def get_engine():
    global _engine
    if _engine is None:
        settings = get_settings()
        _engine = create_engine(settings.database_url, echo=False, future=True)
    return _engine


def init_db() -> None:
    from app import models  # noqa: F401 - ensure models are registered

    engine = get_engine()
    SQLModel.metadata.create_all(engine)
    _ensure_optional_columns(engine)


def get_session() -> Generator[Session, None, None]:
    session = Session(get_engine())
    try:
        yield session
    finally:
        session.close()


def _ensure_optional_columns(engine) -> None:
    with engine.connect() as conn:
        result = conn.execute(text("PRAGMA table_info(beat);"))
        column_names = {row[1] for row in result}
        if "loop_count" not in column_names:
            conn.execute(text("ALTER TABLE beat ADD COLUMN loop_count INTEGER DEFAULT 1"))
        if "optimized_audio_path" not in column_names:
            conn.execute(text("ALTER TABLE beat ADD COLUMN optimized_audio_path TEXT"))
