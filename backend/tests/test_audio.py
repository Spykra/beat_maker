"""Tests for app/utils/audio.py — pure utility functions."""

from __future__ import annotations

import base64

import numpy as np
import pytest

from app.utils.audio import (
    apply_mastering_chain,
    audio_to_wav_bytes,
    compose_prompt,
    encode_audio_base64,
)


# ---------------------------------------------------------------------------
# compose_prompt
# ---------------------------------------------------------------------------
class TestComposePrompt:
    def test_genre_and_prompt(self):
        result = compose_prompt("chill vibes", "lofi")
        assert result == "lofi. chill vibes"

    def test_prompt_with_whitespace(self):
        result = compose_prompt("  padded prompt  ", "jazz")
        assert result == "jazz. padded prompt"

    def test_empty_prompt(self):
        result = compose_prompt("", "rock")
        assert result == "rock"

    def test_empty_genre(self):
        result = compose_prompt("nice beat", "")
        assert result == "nice beat"

    def test_both_empty(self):
        result = compose_prompt("", "")
        assert result == ""

    def test_whitespace_only_prompt(self):
        result = compose_prompt("   ", "edm")
        assert result == "edm"


# ---------------------------------------------------------------------------
# audio_to_wav_bytes
# ---------------------------------------------------------------------------
class TestAudioToWavBytes:
    def test_returns_bytes(self):
        audio = np.zeros((1000, 1), dtype=np.float32)
        result = audio_to_wav_bytes(audio, 16000)
        assert isinstance(result, bytes)

    def test_wav_header_magic(self):
        """WAV files start with the RIFF magic bytes."""
        audio = np.zeros((1000, 1), dtype=np.float32)
        wav = audio_to_wav_bytes(audio, 16000)
        assert wav[:4] == b"RIFF"
        assert wav[8:12] == b"WAVE"

    def test_stereo_audio(self):
        audio = np.zeros((1000, 2), dtype=np.float32)
        result = audio_to_wav_bytes(audio, 32000)
        assert isinstance(result, bytes)
        assert len(result) > 44  # at least the header

    def test_single_sample(self):
        audio = np.array([[0.5]], dtype=np.float32)
        result = audio_to_wav_bytes(audio, 8000)
        assert isinstance(result, bytes)


# ---------------------------------------------------------------------------
# encode_audio_base64
# ---------------------------------------------------------------------------
class TestEncodeAudioBase64:
    def test_roundtrip(self):
        original = b"hello audio bytes"
        encoded = encode_audio_base64(original)
        decoded = base64.b64decode(encoded)
        assert decoded == original

    def test_returns_ascii_str(self):
        encoded = encode_audio_base64(b"\x00\xff\x80")
        assert isinstance(encoded, str)
        # Verify it is valid ASCII (no exceptions)
        encoded.encode("ascii")

    def test_empty_bytes(self):
        encoded = encode_audio_base64(b"")
        assert encoded == ""


# ---------------------------------------------------------------------------
# apply_mastering_chain
# ---------------------------------------------------------------------------
class TestApplyMasteringChain:
    @pytest.fixture()
    def sample_audio(self) -> np.ndarray:
        rng = np.random.default_rng(0)
        return rng.standard_normal((32000, 1)).astype(np.float32) * 0.5

    def test_output_shape_preserved(self, sample_audio: np.ndarray):
        result = apply_mastering_chain(sample_audio, 32000)
        # Output should have the same number of samples (length) and be 2-D
        assert result.shape[0] == sample_audio.shape[0]
        assert result.ndim == 2

    def test_output_dtype(self, sample_audio: np.ndarray):
        result = apply_mastering_chain(sample_audio, 32000)
        assert result.dtype == np.float32

    def test_output_clipped_to_minus_one_one(self, sample_audio: np.ndarray):
        result = apply_mastering_chain(sample_audio, 32000)
        assert np.all(result >= -1.0)
        assert np.all(result <= 1.0)

    def test_no_nans_in_output(self, sample_audio: np.ndarray):
        result = apply_mastering_chain(sample_audio, 32000)
        assert not np.any(np.isnan(result))

    def test_1d_input_gets_expanded(self):
        audio_1d = np.zeros(16000, dtype=np.float32)
        result = apply_mastering_chain(audio_1d, 16000)
        assert result.ndim == 2

    def test_silent_audio(self):
        silence = np.zeros((16000, 1), dtype=np.float32)
        result = apply_mastering_chain(silence, 16000)
        assert result.shape[0] == 16000
        assert not np.any(np.isnan(result))
