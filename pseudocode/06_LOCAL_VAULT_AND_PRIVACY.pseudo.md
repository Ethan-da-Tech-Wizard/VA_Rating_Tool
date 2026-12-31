# Pseudocode 06: Encrypted Local Veteran Vault & Privacy Gate

```text
PROGRAM: VRT_Local_Vault
PURPOSE: Store veteran symptom logs, service history, and walkthrough answers
         strictly locally with owner-only permissions and zero telemetry.

FUNCTION init_vault(vault_path: Path, passphrase: Optional[str] = None):
    1. Ensure parent directory has mode 0700 (owner read/write/execute only).
    2. Open SQLite connection with WAL mode and `PRAGMA secure_delete = ON`.
    3. Create tables:
       - `profiles` (id, era_flags_json, created_at)
       - `symptom_logs` (id, condition_tag, log_date, pain_score, flare_up_bool, notes_enc)
       - `walkthrough_sessions` (id, dc_code, answers_json_enc, updated_at)
    4. IF passphrase provided:
       - Derive 32-byte key using PBKDF2-HMAC-SHA256 (600,000 iterations) + random salt.
       - Encrypt `notes_enc` and `answers_json_enc` using AES-256-GCM before SQLite write.
    5. Never log veteran notes to stdout, crash logs, or temp files.
END FUNCTION

FUNCTION export_encrypted_backup(vault_path: Path, dest_zip: Path):
    1. Checkpoint SQLite WAL (`PRAGMA wal_checkpoint(TRUNCATE)`).
    2. Copy encrypted vault DB to user-chosen USB/backup folder with timestamp.
END FUNCTION
```
