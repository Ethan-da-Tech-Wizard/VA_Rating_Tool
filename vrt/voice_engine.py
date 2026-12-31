# ==============================================================================
# PROGRAM:       vrt/voice_engine.py - Offline STT (pywhispercpp) & TTS (Piper/OS)
# PROGRAMMER:    Magi 4 (antigravity)
# LAST MODIFIED: 2026-12-31
# PURPOSE:       Provides offline Speech-to-Text (pywhispercpp + ggml-tiny.en.bin)
#                and Text-to-Speech (OS built-in voice default or GPL-compatible
#                piper-tts voices such as en_US-ljspeech-medium / en_US-joe-medium;
#                explicitly blocks en_US-lessac-medium) with plain-English error
#                messages for elderly users.
# ==============================================================================
"""Offline Speech-to-Text & GPL-Compatible Text-to-Speech Engine."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import re
from typing import Callable, Optional

# Banned research-only / non-commercial voice model (incompatible with GPL-3.0)
BANNED_TTS_VOICES = frozenset({"en_US-lessac-medium"})
_SILENCE_TOKENS = frozenset({"", "[BLANK_AUDIO]", "[MUSIC]", "(silence)"})


@dataclass(frozen=True)
class STTResult:
    """Result of offline speech-to-text transcription."""

    ok: bool
    text: str = ""
    error: str = ""


def strip_markdown_for_speech(text: str) -> str:
    """Cleans Markdown formatting and URLs so spoken output sounds natural.

    Args:
        text: Raw Markdown or UI text.

    Returns:
        Plain spoken-friendly string.
    """
    cleaned = re.sub(r"https?://\S+", "", text)
    cleaned = re.sub(r"[*_`#>]+", " ", cleaned)
    return re.sub(r"\s+", " ", cleaned).strip()


class OfflineSTT:
    """Offline Speech-to-Text wrapper around pywhispercpp (ggml-tiny.en.bin)."""

    def __init__(
        self,
        model_path: Optional[Path] = None,
        transcriber: Optional[Callable[[bytes], str]] = None,
    ) -> None:
        """Initializes offline STT if model file or custom transcriber is available."""
        self.model_path = model_path
        self._transcriber = transcriber
        self._model = None
        self.available = transcriber is not None or (model_path is not None and model_path.is_file())

    def transcribe_wav(self, wav_bytes: bytes) -> STTResult:
        """Transcribes 16 kHz mono WAV bytes offline with plain-English error handling.

        Args:
            wav_bytes: Raw WAV audio bytes from browser AudioContext capture.

        Returns:
            STTResult indicating success or a plain-English error for the veteran.
        """
        if not self.available:
            return STTResult(
                ok=False,
                error="Voice typing model is not installed yet. You can type or use your computer's dictation.",
            )
        if not wav_bytes.startswith(b"RIFF") or len(wav_bytes) < 3200:
            return STTResult(
                ok=False,
                error="No speech was heard. Tap Speak, wait one second, and talk clearly.",
            )
        if len(wav_bytes) > 15 * 1024 * 1024:
            return STTResult(
                ok=False,
                error="Recording was too long (over 15 MB). Please keep each answer under 60 seconds.",
            )

        try:
            if self._transcriber is not None:
                text = self._transcriber(wav_bytes).strip()
            else:
                from pywhispercpp.model import Model  # type: ignore[import-not-found]
                if self._model is None:
                    self._model = Model(str(self.model_path), n_threads=4)
                text = " ".join(seg.text for seg in self._model.transcribe(wav_bytes)).strip()
        except Exception:
            return STTResult(ok=False, error="Could not understand audio. Please try again or type your answer.")

        if text in _SILENCE_TOKENS:
            return STTResult(ok=False, error="Nothing heard. Check that your microphone is not muted.")
        return STTResult(ok=True, text=text)


def validate_piper_voice_path(voice_path: Path) -> None:
    """Rejects non-commercial/banned Piper voice models (e.g., en_US-lessac-medium).

    Args:
        voice_path: Path to a .onnx Piper voice file.

    Raises:
        ValueError: If the voice name is in BANNED_TTS_VOICES.
    """
    for banned in BANNED_TTS_VOICES:
        if banned in voice_path.name:
            raise ValueError(f"Voice '{banned}' is research-only/non-commercial and prohibited under GPL-3.0.")
