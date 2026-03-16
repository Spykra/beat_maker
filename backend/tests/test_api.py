"""Tests for API endpoints via FastAPI TestClient."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient


# ---------------------------------------------------------------------------
# GET /api/health
# ---------------------------------------------------------------------------
class TestHealthEndpoint:
    def test_health_ok(self, client: TestClient):
        resp = client.get("/api/health")
        assert resp.status_code == 200
        body = resp.json()
        assert body["status"] == "ok"
        assert "model_name" in body
        assert "device" in body


# ---------------------------------------------------------------------------
# POST /api/generate
# ---------------------------------------------------------------------------
class TestGenerateEndpoint:
    def test_generate_success(self, client: TestClient):
        resp = client.post("/api/generate", data={"genre": "lofi", "prompt": "chill vibes"})
        assert resp.status_code == 200
        body = resp.json()
        assert body["audio_format"] == "wav"
        assert body["optimized_audio_format"] == "wav"
        assert body["sample_rate"] == 32000
        assert "audio_b64" in body
        assert "optimized_audio_b64" in body
        assert body["metadata"]["genre"] == "lofi"
        assert body["library_entry_id"] is not None

    def test_generate_empty_prompt(self, client: TestClient):
        resp = client.post("/api/generate", data={"genre": "jazz", "prompt": ""})
        assert resp.status_code == 200
        body = resp.json()
        # When prompt is empty the router falls back to "Original beat"
        assert "jazz" in body["metadata"]["prompt"].lower()

    def test_generate_prompt_omitted(self, client: TestClient):
        """Prompt defaults to empty string in the Form definition."""
        resp = client.post("/api/generate", data={"genre": "rock"})
        assert resp.status_code == 200

    @pytest.mark.parametrize("genre", ["hip hop", "trap", "lofi", "pop", "rock", "metal", "edm", "classical", "jazz"])
    def test_generate_all_valid_genres(self, client: TestClient, genre: str):
        resp = client.post("/api/generate", data={"genre": genre, "prompt": "test"})
        assert resp.status_code == 200

    def test_generate_invalid_genre(self, client: TestClient):
        resp = client.post("/api/generate", data={"genre": "country", "prompt": "yee haw"})
        assert resp.status_code == 422
        assert "Invalid genre" in resp.json()["detail"]

    def test_generate_missing_genre(self, client: TestClient):
        resp = client.post("/api/generate", data={"prompt": "test"})
        assert resp.status_code == 422

    def test_generate_genre_case_insensitive(self, client: TestClient):
        resp = client.post("/api/generate", data={"genre": "LoFi", "prompt": "test"})
        assert resp.status_code == 200

    def test_generate_genre_stripped(self, client: TestClient):
        resp = client.post("/api/generate", data={"genre": "  jazz  ", "prompt": "test"})
        assert resp.status_code == 200


# ---------------------------------------------------------------------------
# GET /api/beats
# ---------------------------------------------------------------------------
class TestListBeatsEndpoint:
    def test_empty_library(self, client: TestClient):
        resp = client.get("/api/beats")
        assert resp.status_code == 200
        assert resp.json() == []

    def test_list_after_generate(self, client: TestClient):
        # Generate a beat first
        gen_resp = client.post("/api/generate", data={"genre": "pop", "prompt": "upbeat"})
        assert gen_resp.status_code == 200

        resp = client.get("/api/beats")
        assert resp.status_code == 200
        beats = resp.json()
        assert len(beats) == 1
        assert beats[0]["metadata"]["genre"] == "pop"
        assert "/audio" in beats[0]["audio_url"]

    def test_list_multiple_beats(self, client: TestClient):
        for genre in ["pop", "jazz", "rock"]:
            client.post("/api/generate", data={"genre": genre, "prompt": "test"})

        resp = client.get("/api/beats")
        assert resp.status_code == 200
        assert len(resp.json()) == 3


# ---------------------------------------------------------------------------
# GET /api/beats/{id}/audio
# ---------------------------------------------------------------------------
class TestStreamBeatEndpoint:
    def test_not_found(self, client: TestClient):
        resp = client.get("/api/beats/99999/audio")
        assert resp.status_code == 404

    def test_stream_after_generate(self, client: TestClient):
        gen_resp = client.post("/api/generate", data={"genre": "edm", "prompt": "drop"})
        assert gen_resp.status_code == 200
        beat_id = gen_resp.json()["library_entry_id"]

        resp = client.get(f"/api/beats/{beat_id}/audio")
        assert resp.status_code == 200
        assert resp.headers["content-type"] == "audio/wav"
        # Verify WAV header
        assert resp.content[:4] == b"RIFF"

    def test_optimized_not_found(self, client: TestClient):
        resp = client.get("/api/beats/99999/audio/optimized")
        assert resp.status_code == 404


# ---------------------------------------------------------------------------
# GET /api/beats/{id}/audio/optimized
# ---------------------------------------------------------------------------
class TestStreamOptimizedBeatEndpoint:
    def test_optimized_stream_after_generate(self, client: TestClient):
        gen_resp = client.post("/api/generate", data={"genre": "trap", "prompt": "hard"})
        assert gen_resp.status_code == 200
        beat_id = gen_resp.json()["library_entry_id"]

        resp = client.get(f"/api/beats/{beat_id}/audio/optimized")
        assert resp.status_code == 200
        assert resp.headers["content-type"] == "audio/wav"


# ---------------------------------------------------------------------------
# Settings defaults (tested via /health and config import)
# ---------------------------------------------------------------------------
class TestSettingsDefaults:
    def test_default_model_name(self):
        from app.core.config import Settings

        s = Settings()
        assert s.musicgen_model_name == "facebook/musicgen-large"

    def test_default_sample_rate(self):
        from app.core.config import Settings

        s = Settings()
        assert s.sample_rate == 32000

    def test_default_max_generation_seconds(self):
        from app.core.config import Settings

        s = Settings()
        assert s.max_generation_seconds == 15

    def test_default_base_generation_seconds(self):
        from app.core.config import Settings

        s = Settings()
        assert s.base_generation_seconds == 12

    def test_default_database_url(self):
        from app.core.config import Settings

        s = Settings()
        assert s.database_url == "sqlite:///storage/beatmaker.db"

    def test_default_loop_repetitions(self):
        from app.core.config import Settings

        s = Settings()
        assert s.loop_repetitions == 2
