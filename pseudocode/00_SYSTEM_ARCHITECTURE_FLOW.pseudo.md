# Pseudocode 00: End-to-End System Architecture & Startup Flow

```text
PROGRAM: VRT_Main_Orchestrator
PURPOSE: Single-click startup, loopback server lifecycle, and safe routing
         for VA Rating Tool (VRT).

CONSTANTS:
    HOST = "127.0.0.1"              # Never bind 0.0.0.0 (security invariant)
    DEFAULT_PORT = 8765             # Fallback to ephemeral free port if busy
    DATA_DIR = USER_HOME / "VRT_Data"
    KNOWLEDGE_DB = APP_DIR / "resources" / "vrt_knowledge.db"
    VAULT_DB = DATA_DIR / "veteran_vault.db"

FUNCTION startup_vrt():
    1. Ensure DATA_DIR exists with owner-only permissions (chmod 0700).
    2. Generate per-session random 32-byte hex CSRF_TOKEN in memory.
    3. Verify KNOWLEDGE_DB integrity:
       - IF KNOWLEDGE_DB missing or empty:
           - Load bundled seed snapshot OR prompt "Download Official VA Rules? (1 click)".
       - Open read-only SQLite connection; verify FTS5 + sqlite-vec tables exist.
    4. Initialize VAULT_DB (local veteran symptom logs & saved walkthroughs):
       - Create tables if first run: `profiles`, `symptom_logs`, `walkthrough_sessions`.
    5. Check GEMINI_API_KEY in local config / OS keyring:
       - IF key present -> set mode = "HYBRID_COACH_READY", record tier ("free" or "paid").
       - ELSE -> set mode = "OFFLINE_DETERMINISTIC_ONLY" (zero errors, full offline features).
    6. Select free loopback port on HOST (try DEFAULT_PORT, else OS-assigned port).
    7. Start FastAPI + Uvicorn server in background thread with CSRF_TOKEN middleware.
    8. Open default web browser to:
       "http://127.0.0.1:{port}/?token={CSRF_TOKEN}"
    9. Block until user clicks "Exit Safely" or process receives SIGINT/SIGTERM:
       - Flush VAULT_DB WAL, zero CSRF_TOKEN, exit cleanly with code 0.
END FUNCTION
```
