from __future__ import annotations

import base64
import io

import numpy as np
import soundfile as sf
from pedalboard import (
    Compressor,
    HighpassFilter,
    Limiter,
    LowpassFilter,
    Pedalboard,
    Reverb,
)


def compose_prompt(base_prompt: str, genre: str) -> str:
    return ". ".join(filter(None, [genre, base_prompt.strip()]))


def audio_to_wav_bytes(audio: np.ndarray, sample_rate: int) -> bytes:
    """Serialize audio array to WAV bytes."""
    with io.BytesIO() as buffer:
        sf.write(buffer, audio, samplerate=sample_rate, format="WAV")
        return buffer.getvalue()


def encode_audio_base64(audio_bytes: bytes) -> str:
    return base64.b64encode(audio_bytes).decode("ascii")


def apply_mastering_chain(audio: np.ndarray, sample_rate: int) -> np.ndarray:
    """Apply a lightweight mastering chain to enhance the generated audio."""

    board = Pedalboard(
        [
            HighpassFilter(cutoff_frequency_hz=35.0),
            LowpassFilter(cutoff_frequency_hz=17000.0),
            Compressor(threshold_db=-18.0, ratio=2.5, attack_ms=5.0, release_ms=80.0),
            Reverb(room_size=0.25, damping=0.35, wet_level=0.18, dry_level=0.85, width=0.8),
            Limiter(threshold_db=-0.2),
        ]
    )

    audio = np.asarray(audio, dtype=np.float32)
    if audio.ndim == 1:
        audio = audio[:, None]

    processed = board(audio.T, sample_rate)
    processed = processed.T

    if processed.ndim == 1:
        processed = processed[:, None]
    mask = np.isnan(processed)
    if np.any(mask):
        processed = np.where(mask, audio, processed)
    processed = np.nan_to_num(processed, nan=0.0, posinf=0.0, neginf=0.0)
    processed = np.clip(processed, -1.0, 1.0)
    return processed.astype(np.float32)
