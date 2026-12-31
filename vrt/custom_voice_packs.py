# ==============================================================================
# PROGRAM:       vrt/custom_voice_packs.py - Human-Recorded Voice Walkthrough Packs
# PROGRAMMER:    Magi 4 (antigravity)
# LAST MODIFIED: 2026-12-31
# PURPOSE:       Allows Ethan, family members, or VSO volunteers to record or
#                drop in real human audio walkthroughs (.wav, .mp3, .m4a, .ogg)
#                under VRT_Data/voice_packs/<pack_id>/<guide-slug>.wav so
#                veterans who dislike AI/computer voices can listen to a warm
#                human voice instead. Enforces strict path-traversal safety.
# ==============================================================================
"""Custom human-recorded voice packs for the walkthrough.

A person can save a WAV, MP3, M4A, MP4, OGG, or WEBM clip under
VRT_Data/voice_packs. The page plays that clip instead of the computer voice.
A name with a parent folder is refused.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import re
from typing import List, Optional

# The browser records WebM or MP4. Those two sit with the file-drop formats.
ALLOWED_AUDIO_EXTS = (".wav", ".mp3", ".m4a", ".ogg", ".webm", ".mp4")
_SAFE_NAME_RE = re.compile(r"^[a-z0-9][a-z0-9_-]{0,48}$")


@dataclass(frozen=True)
class VoicePackInfo:
    """Metadata describing one human-recorded voice walkthrough pack."""

    pack_id: str
    clip_count: int
    slugs: List[str]


def is_safe_voice_name(value: str) -> bool:
    """Validates pack_id and guide_slug to block path traversal ('..', '/')."""
    return bool(_SAFE_NAME_RE.match(value.strip().lower()))


def list_human_voice_packs(data_dir: Path) -> List[VoicePackInfo]:
    """Lists all valid human-recorded voice packs in data_dir/voice_packs/.

    Args:
        data_dir: Veteran's local VRT_Data directory.

    Returns:
        Sorted list of VoicePackInfo summaries.
    """
    packs_root = data_dir / "voice_packs"
    if not packs_root.is_dir():
        return []

    packs: List[VoicePackInfo] = []
    for subdir in sorted(packs_root.iterdir(), key=lambda p: p.name.lower()):
        if not subdir.is_dir() or not is_safe_voice_name(subdir.name):
            continue
        slugs = sorted(
            {
                f.stem.lower()
                for f in subdir.iterdir()
                if f.is_file() and f.suffix.lower() in ALLOWED_AUDIO_EXTS and is_safe_voice_name(f.stem)
            }
        )
        packs.append(VoicePackInfo(pack_id=subdir.name, clip_count=len(slugs), slugs=slugs))
    return packs


def resolve_guide_audio(data_dir: Path, pack_id: str, guide_slug: str) -> Optional[Path]:
    """Resolves a human-recorded clip for guide_slug, or None to fall back to OS/TTS.

    Args:
        data_dir: Veteran's local VRT_Data directory.
        pack_id: Name of the selected human voice pack (e.g., "ethan").
        guide_slug: Normalized spoken guide slug (e.g., "check-my-percents").

    Returns:
        Resolved Path inside pack_dir, or None if missing or unsafe.
    """
    if not is_safe_voice_name(pack_id) or not is_safe_voice_name(guide_slug):
        return None
    pack_dir = (data_dir / "voice_packs" / pack_id.strip().lower()).resolve()
    if not pack_dir.is_dir():
        return None

    clean_slug = guide_slug.strip().lower()
    for ext in ALLOWED_AUDIO_EXTS:
        candidate = (pack_dir / f"{clean_slug}{ext}").resolve()
        if candidate.is_file() and candidate.parent == pack_dir:
            return candidate
    return None


def save_recorded_clip(
    data_dir: Path,
    pack_id: str,
    guide_slug: str,
    audio_bytes: bytes,
    ext: str = ".wav",
) -> Path:
    """Saves a human-recorded audio clip safely inside VRT_Data/voice_packs/.

    Args:
        data_dir: Veteran's local VRT_Data directory.
        pack_id: Pack identifier (e.g., "ethan").
        guide_slug: Spoken guide slug (e.g., "first-time-the-program-opens").
        audio_bytes: Non-empty audio payload.
        ext: Audio extension (.wav, .mp3, .m4a, .ogg).

    Returns:
        Path to the saved audio file.

    Raises:
        ValueError: If pack_id, guide_slug, extension, or audio_bytes is invalid.
    """
    clean_pack = pack_id.strip().lower()
    clean_slug = guide_slug.strip().lower()
    clean_ext = ext.strip().lower()
    if not is_safe_voice_name(clean_pack) or not is_safe_voice_name(clean_slug):
        raise ValueError("Invalid voice pack or guide name.")
    if clean_ext not in ALLOWED_AUDIO_EXTS:
        raise ValueError(
            f"Unsupported audio format '{clean_ext}'. Use WAV, MP3, M4A, MP4, OGG, or WEBM."
        )
    if not audio_bytes:
        raise ValueError("Audio recording is empty.")

    target_dir = data_dir / "voice_packs" / clean_pack
    target_dir.mkdir(parents=True, exist_ok=True)
    target = target_dir / f"{clean_slug}{clean_ext}"
    # One clip per guide. An older WAV must not keep playing after a new WEBM.
    for old_ext in ALLOWED_AUDIO_EXTS:
        if old_ext == clean_ext:
            continue
        old = target_dir / f"{clean_slug}{old_ext}"
        if old.is_file():
            old.unlink()
    target.write_bytes(audio_bytes)
    return target
