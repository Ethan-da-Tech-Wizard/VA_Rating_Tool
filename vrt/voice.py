#!/usr/bin/env python3
"""
PROGRAM:       vrt/voice.py - Offline Speech-to-Text (pywhispercpp) & Text-to-Speech (piper-tts).
PROGRAMMER:    Magi 3 (antigravity)
LAST MODIFIED: 2026-12-31
PURPOSE:       Provides 100% offline voice input and read-aloud synthesis for senior
               veterans without streaming audio to cloud servers:
                 - `OfflineSTT`: wraps `pywhispercpp` (`ggml-tiny.en.bin`), validates WAV
                   header/length, filters silence tokens, and handles missing models cleanly.
                 - `OfflineTTS`: wraps `piper-tts` (`en_US-joe-medium.onnx` CC0 or
                   `en_US-ljspeech-medium.onnx` Public Domain — never research-only models),
                   cleans markdown/URLs, and supports `normal` / `slow` playback speed.
"""

from __future__ import annotations

from dataclasses import dataclass
import io
from pathlib import Path
import re
from typing import Optional
import wave


# Maximum upload size for a single 60-second 16 kHz mono WAV prompt (15 MB).
MAX_WAV_BYTES = 15 * 1024 * 1024

# Minimum WAV byte length (~0.1s at 16 kHz mono 16-bit) to ignore accidental taps.
MIN_WAV_BYTES = 3200

# Whisper tokens emitted for silence/background noise rather than real speech.
SILENCE_TOKENS = frozenset({"", "[BLANK_AUDIO]", "[MUSIC]", "(silence)"})


@dataclass(frozen=True)
class STTResult:
    """Result returned by `OfflineSTT.transcribe_wav`."""

    ok: bool
    text: str = ""
    error: str = ""


def strip_markdown_and_urls(text: str) -> str:
    """Clean markdown formatting and URLs so TTS reads smoothly aloud.

    Args:
        text: Raw markdown or plain text string.

    Returns:
        Clean spoken-friendly plain text.
    """
    cleaned = re.sub(r"https?://\S+", "", text or "")
    cleaned = re.sub(r"[*_`#>]+", " ", cleaned)
    cleaned = cleaned.replace("38 CFR §", "38 C F R section")
    return re.sub(r"\s+", " ", cleaned).strip()


class OfflineSTT:
    """100% offline Speech-to-Text engine backed by `pywhispercpp`."""

    def __init__(self, model_path: Optional[Path] = None) -> None:
        """Initialize offline STT if `model_path` and `pywhispercpp` are present.

        Args:
            model_path: Path to GGML Whisper model (e.g. `ggml-tiny.en.bin`).
        """
        self.available = False
        self.model = None
        if model_path is None or not model_path.is_file():
            return
        try:
            from pywhispercpp.model import Model  # type: ignore[import-not-found]

            self.model = Model(str(model_path), n_threads=4)
            self.available = True
        except Exception:
            self.available = False
            self.model = None

    def transcribe_wav(self, wav_bytes: bytes) -> STTResult:
        """Transcribe 16 kHz mono WAV bytes offline without touching the network.

        Args:
            wav_bytes: Raw WAV file bytes from browser AudioContext resampler.

        Returns:
            STTResult with `ok=True` and transcript, or plain-English error message.
        """
        if not self.available or self.model is None:
            return STTResult(
                ok=False,
                error="Voice typing file missing. You can still type or use your computer's dictation.",
            )
        if not wav_bytes or len(wav_bytes) < MIN_WAV_BYTES:
            return STTResult(
                ok=False,
                error="No speech heard. Hold or tap Speak and talk clearly.",
            )
        if len(wav_bytes) > MAX_WAV_BYTES:
            return STTResult(
                ok=False,
                error="Recording was too long (over 60 seconds). Please try a shorter question.",
            )
        if not wav_bytes.startswith(b"RIFF"):
            return STTResult(
                ok=False,
                error="Audio format was not WAV. Please retry using the Speak button.",
            )

        try:
            segments = self.model.transcribe(wav_bytes)
            transcript = " ".join(getattr(seg, "text", str(seg)) for seg in segments).strip()
        except Exception:
            return STTResult(
                ok=False,
                error="Could not understand that recording. Please try speaking again.",
            )

        if transcript in SILENCE_TOKENS:
            return STTResult(
                ok=False,
                error="Nothing heard. Check that your microphone is not muted.",
            )
        return STTResult(ok=True, text=transcript)


class OfflineTTS:
    """100% offline Text-to-Speech synthesizer backed by `piper-tts`."""

    def __init__(self, voice_onnx_path: Optional[Path] = None) -> None:
        """Load a licensed Piper voice model if `.onnx` and `.onnx.json` exist.

        Args:
            voice_onnx_path: Path to CC0/PD Piper `.onnx` model (never `lessac`).
        """
        self.voice = None
        self.available = False
        if voice_onnx_path is None or not voice_onnx_path.is_file():
            return
        # Require sidecar JSON config and block non-commercial `lessac` model.
        config_path = Path(f"{voice_onnx_path}.json")
        if "lessac" in voice_onnx_path.name.lower() or not config_path.is_file():
            return
        try:
            from piper.voice import PiperVoice  # type: ignore[import-not-found]

            self.voice = PiperVoice.load(str(voice_onnx_path), config_path=str(config_path))
            self.available = True
        except Exception:
            self.voice = None
            self.available = False

    def synthesize_to_wav(self, text: str, speed: str = "normal") -> Optional[bytes]:
        """Synthesize clean spoken text into in-memory WAV bytes.

        Args:
            text: Text to read aloud.
            speed: `"normal"` (1.08) or `"slow"` (1.28) for senior clarity.

        Returns:
            WAV bytes if Piper is loaded, else None (UI falls back to local OS TTS).
        """
        clean = strip_markdown_and_urls(text)
        if not clean or not self.available or self.voice is None:
            return None

        length_scale = 1.28 if speed == "slow" else 1.08
        buf = io.BytesIO()
        try:
            with wave.open(buf, "wb") as wav_file:
                self.voice.synthesize(clean, wav_file, length_scale=length_scale)
            return buf.getvalue()
        except Exception:
            return None
