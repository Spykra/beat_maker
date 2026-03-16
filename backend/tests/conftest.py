from __future__ import annotations

from collections.abc import Generator
from unittest.mock import MagicMock

import numpy as np
import pytest
from fastapi.testclient import TestClient
from sqlalchemy.pool import StaticPool
from sqlmodel import Session, SQLModel, create_engine

from app.core.config import Settings
from app.db import get_session


@pytest.fixture(name="settings")
def fixture_settings(tmp_path) -> Settings:
    """Test settings with in-memory DB and tmp storage."""
    return Settings(
        musicgen_model_name="facebook/musicgen-small",
        musicgen_device="cpu",
        max_generation_seconds=5,
        base_generation_seconds=3,
        sample_rate=32000,
        enable_melody_conditioning=False,
        data_dir=str(tmp_path / "storage"),
        database_url="sqlite://",
        loop_repetitions=2,
    )


@pytest.fixture(name="engine")
def fixture_engine():
    """Create an in-memory SQLite engine with StaticPool so it persists across connections."""
    engine = create_engine(
        "sqlite://",
        echo=False,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    from app import models  # noqa: F401

    SQLModel.metadata.create_all(engine)
    return engine


@pytest.fixture(name="session")
def fixture_session(engine) -> Generator[Session, None, None]:
    """Provide a transactional session for tests."""
    with Session(engine) as session:
        yield session


@pytest.fixture(name="mock_generator")
def fixture_mock_generator() -> MagicMock:
    """A mock MusicGenerator that returns deterministic audio."""
    gen = MagicMock()
    gen.device = "cpu"
    gen.generate.return_value = (
        np.random.default_rng(42).standard_normal((32000, 1)).astype(np.float32),
        32000,
    )
    return gen


@pytest.fixture(name="client")
def fixture_client(
    settings: Settings,
    engine,
    mock_generator: MagicMock,
    tmp_path,
) -> Generator[TestClient, None, None]:
    """
    Provide a TestClient with overridden dependencies:
    - in-memory DB session (shared via StaticPool)
    - test settings
    - mocked generator (no ML model loaded)
    """
    import app.db as db_mod
    import app.routers.generate as gen_mod
    import app.routers.system as sys_mod
    from app.core.config import get_settings as _get_settings
    from app.main import app

    # Inject our test engine into the db module so init_db() uses it
    original_engine = db_mod._engine
    db_mod._engine = engine

    def _override_session() -> Generator[Session, None, None]:
        with Session(engine) as session:
            yield session

    def _override_settings() -> Settings:
        return settings

    def _override_generator(s: Settings | None = None) -> MagicMock:
        return mock_generator

    app.dependency_overrides[get_session] = _override_session
    app.dependency_overrides[_get_settings] = _override_settings

    # Patch get_generator at module level so non-Depends calls are also mocked
    original_gen_generate = gen_mod.get_generator
    original_gen_system = sys_mod.get_generator
    gen_mod.get_generator = _override_generator
    sys_mod.get_generator = _override_generator

    # Ensure storage directories exist
    storage = tmp_path / "storage" / "beats"
    storage.mkdir(parents=True, exist_ok=True)

    with TestClient(app, raise_server_exceptions=False) as tc:
        yield tc

    # Cleanup
    app.dependency_overrides.clear()
    gen_mod.get_generator = original_gen_generate
    sys_mod.get_generator = original_gen_system
    db_mod._engine = original_engine
