from __future__ import annotations

import logging
import threading
from contextlib import contextmanager

import numpy as np
import torch
from transformers import AutoProcessor, MusicgenForConditionalGeneration

from app.core.config import Settings

logger = logging.getLogger(__name__)


class MusicGenerator:
    """Wraps a MusicGen model for conditioned audio generation."""

    def __init__(self, settings: Settings):
        self.settings = settings
        self.device = self._resolve_device(settings.musicgen_device)
        self.dtype = self._resolve_dtype(self.device)
        logger.info("Loading MusicGen model '%s' on %s", settings.musicgen_model_name, self.device)
        self.processor = AutoProcessor.from_pretrained(settings.musicgen_model_name)
        self.model = MusicgenForConditionalGeneration.from_pretrained(
            settings.musicgen_model_name,
            torch_dtype=self.dtype,
        )
        self.model.to(self.device, dtype=self.dtype)
        self.model.eval()
        for module in self.model.modules():
            if module.__class__.__name__ == "MusicgenSinusoidalPositionalEmbedding" and (
                not hasattr(module, "offset") or module.offset is None
            ):
                module.offset = 2

    @staticmethod
    def _resolve_device(explicit: str | None) -> str:
        if explicit:
            return explicit
        if torch.cuda.is_available():
            return "cuda"
        if torch.backends.mps.is_available():  # macOS Metal backend has quality issues
            logger.warning(
                "Apple Metal (MPS) detected. Defaulting to CPU for higher audio quality. "
                "Set BEATMAKER_MUSICGEN_DEVICE=mps to force MPS."
            )
            return "cpu"
        return "cpu"

    @staticmethod
    def _resolve_dtype(device: str) -> torch.dtype:
        if device == "cuda":
            return torch.float16
        return torch.float32

    @contextmanager
    def _inference_mode(self):
        with torch.inference_mode():
            yield

    def _sanitize_duration(self, requested_seconds: int) -> int:
        return int(min(requested_seconds, self.settings.max_generation_seconds))

    def _duration_to_tokens(self, seconds: int) -> int:
        # Empirical: MusicGen uses ~50 tokens per second of audio.
        return max(seconds * 50, 50)

    def generate(
        self,
        prompt: str,
        duration_seconds: int,
        guidance_scale: float = 3.0,
    ) -> tuple[np.ndarray, int]:
        """
        Generate audio conditioned on text and optional melody waveforms.

        Returns:
            audio array (float32, shape [samples, channels]), sample rate.
        """
        duration_seconds = self._sanitize_duration(duration_seconds)
        audio_inputs = None
        sr = self.settings.sample_rate

        inputs = self.processor(
            text=[prompt],
            audio=audio_inputs,
            sampling_rate=sr if audio_inputs is not None else None,
            padding=True,
            return_tensors="pt",
        )
        tensor_inputs = {
            key: value.to(self.device) if isinstance(value, torch.Tensor) else value for key, value in inputs.items()
        }
        max_new_tokens = self._duration_to_tokens(duration_seconds)

        with self._inference_mode():
            audio_values = self.model.generate(
                **tensor_inputs,
                do_sample=True,
                guidance_scale=guidance_scale,
                max_new_tokens=max_new_tokens,
            )

        # Output is (batch, channels, samples)
        audio = audio_values[0].cpu().numpy()
        audio = np.transpose(audio)  # -> (samples, channels)
        model_sr = getattr(self.model.generation_config, "sample_rate", None)
        if model_sr is None:
            model_sr = getattr(self.model.config, "sample_rate", self.settings.sample_rate)
        return audio, int(model_sr)


_generator_instance: MusicGenerator | None = None
_generator_lock = threading.Lock()


def get_generator(settings: Settings) -> MusicGenerator:
    global _generator_instance
    if _generator_instance is None:
        with _generator_lock:
            if _generator_instance is None:
                _generator_instance = MusicGenerator(settings)
    return _generator_instance
