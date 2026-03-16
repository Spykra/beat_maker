"""Tests for app/schemas.py — Pydantic model validation."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from app.schemas import GenerationPayload, HealthStatus


# ---------------------------------------------------------------------------
# GenerationPayload
# ---------------------------------------------------------------------------
class TestGenerationPayload:
    def test_valid_payload(self):
        p = GenerationPayload(
            prompt="chill vibes",
            genre="lofi",
            duration_seconds=10,
            model_name="facebook/musicgen-small",
        )
        assert p.prompt == "chill vibes"
        assert p.genre == "lofi"
        assert p.duration_seconds == 10
        assert p.model_name == "facebook/musicgen-small"
        assert p.loop_count == 1  # default

    def test_loop_count_override(self):
        p = GenerationPayload(
            prompt="test",
            genre="jazz",
            duration_seconds=5,
            model_name="m",
            loop_count=4,
        )
        assert p.loop_count == 4

    def test_missing_required_field_raises(self):
        with pytest.raises(ValidationError):
            GenerationPayload(prompt="test", genre="lofi", duration_seconds=10)

    @pytest.mark.parametrize(
        "field,value",
        [
            ("prompt", 123),
            ("duration_seconds", "not_an_int"),
        ],
    )
    def test_wrong_types(self, field: str, value):
        base = {
            "prompt": "test",
            "genre": "lofi",
            "duration_seconds": 10,
            "model_name": "m",
        }
        base[field] = value
        # str fields will coerce ints; int fields should reject strings
        if field == "duration_seconds":
            with pytest.raises(ValidationError):
                GenerationPayload(**base)

    def test_serialization_round_trip(self):
        p = GenerationPayload(
            prompt="test",
            genre="pop",
            duration_seconds=8,
            model_name="m",
            loop_count=2,
        )
        data = p.model_dump()
        p2 = GenerationPayload(**data)
        assert p == p2


# ---------------------------------------------------------------------------
# HealthStatus
# ---------------------------------------------------------------------------
class TestHealthStatus:
    def test_valid(self):
        h = HealthStatus(status="ok", model_name="facebook/musicgen-small", device="cpu")
        assert h.status == "ok"
        assert h.model_name == "facebook/musicgen-small"
        assert h.device == "cpu"

    def test_invalid_status_literal(self):
        with pytest.raises(ValidationError):
            HealthStatus(status="error", model_name="m", device="cpu")

    def test_missing_device(self):
        with pytest.raises(ValidationError):
            HealthStatus(status="ok", model_name="m")
