# Pseudocode 11 — Custom Human-Recorded Voice Walkthrough Packs (`FR-14`)

> **Post-M0 Addition (2026-12-31):** Requested by Ethan so veterans who dislike AI/computer voices can listen to real human-recorded walkthroughs recorded by Ethan, family members, or VSO volunteers.

```text
MODULE vrt.custom_voice_packs

ALLOWED_AUDIO_EXTS = (".wav", ".mp3", ".m4a", ".ogg")
SAFE_NAME_RE = r"^[a-z0-9][a-z0-9_-]{0,48}$"

FUNCTION list_human_voice_packs(data_dir: Path) -> List[VoicePackInfo]:
    packs_root = data_dir / "voice_packs"
    IF NOT packs_root.is_dir():
        RETURN []
    packs = []
    FOR subdir IN sorted(packs_root.iterdir()):
        IF subdir.is_dir() AND regex_match(SAFE_NAME_RE, subdir.name.lower()):
            clips = {f.stem: f for f in subdir.iterdir() if f.suffix.lower() IN ALLOWED_AUDIO_EXTS}
            packs.append(VoicePackInfo(pack_id=subdir.name, clip_count=len(clips), slugs=sorted(clips)))
    RETURN packs

FUNCTION resolve_guide_audio(data_dir: Path, pack_id: str, guide_slug: str) -> Optional[Path]:
    // Fail closed against path traversal ("..", "/", etc.)
    IF NOT valid_safe_name(pack_id) OR NOT valid_safe_name(guide_slug):
        RETURN None
    pack_dir = (data_dir / "voice_packs" / pack_id).resolve()
    FOR ext IN ALLOWED_AUDIO_EXTS:
        candidate = (pack_dir / f"{guide_slug}{ext}").resolve()
        IF candidate.is_file() AND candidate.parent == pack_dir:
            RETURN candidate
    RETURN None   // Smoothly falls back to built-in computer voice

FUNCTION save_recorded_clip(data_dir: Path, pack_id: str, guide_slug: str, audio_bytes: bytes, ext: str = ".wav") -> Path:
    // Allows Ethan or a helper to record a walkthrough clip right from the browser
    validate_safe_name(pack_id)
    validate_safe_name(guide_slug)
    validate_ext(ext)
    target = data_dir / "voice_packs" / pack_id / f"{guide_slug}{ext}"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(audio_bytes)
    RETURN target
```
