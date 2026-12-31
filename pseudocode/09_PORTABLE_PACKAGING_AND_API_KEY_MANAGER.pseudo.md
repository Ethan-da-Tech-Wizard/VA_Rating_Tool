# Pseudocode 09 — Portable Packaging, Multi-Key API Switcher & Audible Walkthroughs

```text
MODULE vrt.config.api_keys & vrt.packaging

// ============================================================================
// PART A: MULTI-KEY API SWITCHER (ZERO SECRETS IN GITHUB; SAVES OFFLINE TOO)
// ============================================================================
CLASS APIKeyManager:
    // Keys stored ONLY locally in encrypted vault / OS Keyring (key_id = sha256[:8])
    FUNCTION add_key(label: str, raw_key: str, tier: enum("free", "paid"), test_now: bool = True) -> KeyResult:
        cleaned = strip_quotes_and_env_prefix(raw_key)   // Strips GEMINI_API_KEY= and quotes
        IF NOT cleaned.startswith("AIza") OR len(cleaned) < 20:
            RETURN KeyResult(ok=False, message="That does not look like a Gemini key (usually starts with AIza).")
        IF test_now:
            status = test_gemini_key_live(cleaned)       // Handles 401/403, 429, captive portal, timeout
            IF NOT status.ok:
                RETURN KeyResult(ok=False, message=status.plain_english_error, can_save_untested=True)
        key_id = sha256_hex(cleaned)[:8]
        vault.save_key(key_id=key_id, label=label or "My Gemini Key", tier=tier, key=cleaned)
        RETURN KeyResult(ok=True, message="Key saved! Last 4 characters: ..." + cleaned[-4:])

    FUNCTION handle_quota_or_network_error(err) -> FallbackAction:
        backup_keys = vault.list_other_keys(exclude=vault.active_key_id())
        IF backup_keys:
            RETURN FallbackAction(prompt="This Gemini key hit its limit. Switch to your backup key?",
                                  options=["Switch to Backup Key", "Keep Working Without Internet AI"])
        // Never ask the veteran to install a second local chat program (docs/10)
        RETURN FallbackAction(prompt="Cloud AI is unavailable right now. Showing official VA rules directly.",
                              auto_mode="deterministic_only")

// ============================================================================
// PART B: 100% STANDALONE PORTABLE PACKAGING (PyInstaller --onedir)
// ============================================================================
// IMPORTANT: Always use --onedir (not --onefile, which extracts 300+ MB on every launch).
// Resolve PORTABLE_MODE.txt relative to Path(sys.executable).parent, NOT sys._MEIPASS.
// Single-instance check: if 127.0.0.1:8765 is already listening, open browser tab & exit cleanly.
```
