from __future__ import annotations

import logging
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import get_settings
from app.db import init_db
from app.routers import generate, library, system

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title="Beat Maker API",
        description="Generate new beats from references and genre prompts.",
        version="0.1.0",
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=[
            "http://localhost:5173",
            "http://127.0.0.1:5173",
        ],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(system.router)
    app.include_router(generate.router)
    app.include_router(library.router)

    @app.on_event("startup")
    async def startup_event() -> None:
        logger.info("Beat Maker API starting up")
        storage_root = Path(settings.data_dir)
        storage_root.mkdir(parents=True, exist_ok=True)
        (storage_root / "beats").mkdir(parents=True, exist_ok=True)

        if settings.database_url.startswith("sqlite:///"):
            db_path = Path(settings.database_url.replace("sqlite:///", ""))
            db_path.parent.mkdir(parents=True, exist_ok=True)

        init_db()

    return app


app = create_app()
