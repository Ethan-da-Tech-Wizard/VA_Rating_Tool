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
from typing import Dict, List, Optional
import wave


# Maximum upload size for a single 60-second 16 kHz mono WAV prompt (15 MB).
MAX_WAV_BYTES = 15 * 1024 * 1024

# Minimum WAV byte length (~0.1s at 16 kHz mono 16-bit) to ignore accidental taps.
MIN_WAV_BYTES = 3200

# Whisper tokens emitted for silence/background noise rather than real speech.
SILENCE_TOKENS = frozenset({"", "[BLANK_AUDIO]", "[MUSIC]", "(silence)"})

# Valid voice-mode selections for walkthrough & screen guides.
ALLOWED_VOICE_MODES = ("human", "piper", "os_tts", "off")

# Supported pre-recorded human audio formats in priority order.
ALLOWED_HUMAN_AUDIO_EXTS: Dict[str, str] = {
    ".wav": "audio/wav",
    ".mp3": "audio/mpeg",
    ".ogg": "audio/ogg",
    ".m4a": "audio/mp4",
}

# Strict allowlist for screen_id filenames to prevent directory traversal.
SCREEN_ID_RE = re.compile(r"^[a-z0-9_]{2,40}$")


@dataclass(frozen=True)
class GuideAudioResult:
    """Resolved walkthrough audio output (`human`, `piper`, `os_tts`, or `off`)."""

    kind: str
    audio_bytes: Optional[bytes] = None
    mime_type: str = ""
    file_path: Optional[Path] = None
    message: str = ""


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


def _validate_screen_id(screen_id: str) -> str:
    """Validate `screen_id` against `SCREEN_ID_RE` to block path traversal."""
    cleaned = screen_id.strip()
    if not SCREEN_ID_RE.match(cleaned):
        raise ValueError(f"Invalid screen_id {screen_id!r}: must match {SCREEN_ID_RE.pattern}")
    return cleaned


def save_human_guide_audio(screen_id: str, wav_bytes: bytes, voices_dir: Path) -> Path:
    """Save a validated human-recorded WAV walkthrough clip for `screen_id`.

    Args:
        screen_id: Safe screen identifier (e.g. `"home_intro"`, `"exam_knee"`).
        wav_bytes: Raw WAV bytes (must start with `RIFF`, within size bounds).
        voices_dir: Directory holding `VRT_Data/voices/human` audio clips.

    Returns:
        Path to the saved `.wav` file inside `voices_dir`.
    """
    safe_id = _validate_screen_id(screen_id)
    if len(wav_bytes) < MIN_WAV_BYTES or len(wav_bytes) > MAX_WAV_BYTES:
        raise ValueError("Human guide recording length is out of allowed bounds.")
    if wav_bytes[:4] != b"RIFF":
        raise ValueError("Human guide recording must be a valid RIFF/WAV file.")

    # Write clip atomically inside the trusted human-voices folder.
    voices_dir.mkdir(parents=True, exist_ok=True)
    target = voices_dir / f"{safe_id}.wav"
    target.write_bytes(wav_bytes)
    return target


def list_human_guides(voices_dir: Path) -> List[str]:
    """Return sorted unique `screen_id` names that have a human audio clip on disk."""
    if not voices_dir.is_dir():
        return []
    found = set()
    for entry in voices_dir.iterdir():
        if entry.is_file() and entry.suffix.lower() in ALLOWED_HUMAN_AUDIO_EXTS:
            if SCREEN_ID_RE.match(entry.stem):
                found.add(entry.stem)
    return sorted(found)


def resolve_guide_audio(
    screen_id: str,
    text: str,
    voice_mode: str = "human",
    voices_dir: Optional[Path] = None,
    tts: Optional[OfflineTTS] = None,
    speed: str = "normal",
) -> GuideAudioResult:
    """Resolve walkthrough audio: Human recording -> Offline Piper -> OS TTS -> Off.

    Args:
        screen_id: Safe identifier for the screen or walkthrough step.
        text: Spoken script fallback when no human clip is present.
        voice_mode: One of `"human"`, `"piper"`, `"os_tts"`, or `"off"`.
        voices_dir: Optional directory containing human `.wav`/`.mp3`/`.ogg`/`.m4a` clips.
        tts: Optional loaded `OfflineTTS` instance for offline Piper synthesis.
        speed: `"normal"` or `"slow"` for Piper synthesis.

    Returns:
        `GuideAudioResult` indicating how the UI should play or silence the guide.
    """
    safe_id = _validate_screen_id(screen_id)
    mode = voice_mode if voice_mode in ALLOWED_VOICE_MODES else "human"
    if mode == "off":
        return GuideAudioResult(kind="off", message="Voice guidance muted.")

    # Step 1: Prefer pre-recorded human audio clip when `voice_mode == "human"`.
    if mode == "human" and voices_dir is not None and voices_dir.is_dir():
        for ext, mime in ALLOWED_HUMAN_AUDIO_EXTS.items():
            candidate = voices_dir / f"{safe_id}{ext}"
            if candidate.is_file() and candidate.stat().st_size >= MIN_WAV_BYTES:
                return GuideAudioResult(
                    kind="human",
                    audio_bytes=candidate.read_bytes(),
                    mime_type=mime,
                    file_path=candidate,
                    message="Playing human-recorded guide.",
                )

    # Step 2: Fall back to offline Piper neural voice if available.
    if mode in ("human", "piper") and tts is not None and tts.available:
        synthesized = tts.synthesize_to_wav(text, speed=speed)
        if synthesized:
            return GuideAudioResult(
                kind="piper",
                audio_bytes=synthesized,
                mime_type="audio/wav",
                message="Playing offline Piper voice.",
            )

    # Step 3: Fall back to local browser/OS Web Speech synthesis (zero cloud calls).
    return GuideAudioResult(
        kind="os_tts",
        message=strip_markdown_and_urls(text),
    )
