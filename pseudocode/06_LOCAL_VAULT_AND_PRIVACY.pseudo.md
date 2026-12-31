# Pseudocode 06 — Encrypted Local Veteran Vault & Secure Exports

```text
MODULE vrt.privacy.vault

// ============================================================================
// ENCRYPTED LOCAL VAULT (ALL PHI ENCRYPTED WITH AES-256-GCM; ZERO PLAINTEXT PHI)
// ============================================================================
SQL_VAULT_SCHEMA:
    CREATE TABLE vault_meta (
        key TEXT PRIMARY KEY, value TEXT NOT NULL
    );  // Stores pbkdf2_salt_b64, key_canary_enc, schema_version

    CREATE TABLE profiles (
        id INTEGER PRIMARY KEY,
        payload_enc BLOB NOT NULL,        // AES-256-GCM(nonce || ciphertext) of name, family, doctors, eras
        updated_at TEXT NOT NULL
    );
    CREATE TABLE symptom_logs (
        id INTEGER PRIMARY KEY,
        payload_enc BLOB NOT NULL         // AES-256-GCM of condition_tag, log_date, pain, flare_up, notes
    );
    CREATE TABLE walkthrough_sessions (
        id INTEGER PRIMARY KEY,
        payload_enc BLOB NOT NULL         // AES-256-GCM of dc_code, answers, updated_at
    );

CLASS LocalVault:
    FUNCTION open_or_create(db_path: Path, passphrase: Optional[str] = None) -> LocalVault:
        db_path.parent.mkdir(parents=True, exist_ok=True)
        os.chmod(db_path.parent, 0o700)
        conn = sqlite3.connect(db_path)
        conn.execute("PRAGMA temp_store = MEMORY")   // Prevent SQLite temp-table disk spills
        IF db_path.exists():
            os.chmod(db_path, 0o600)
        // Key derivation: PBKDF2-HMAC-SHA256 (600,000 iters) from passphrase or random key in OS keyring
        // Verify passphrase against key_canary_enc; fail closed on mismatch (never write plaintext!)
        RETURN LocalVault(conn, db_path, derived_key)

    FUNCTION encrypt_record(table_name: str, record_id: int, plaintext_json: bytes) -> bytes:
        nonce = os.urandom(12)            // Fresh 96-bit nonce per write
        aad = f"{table_name}:{record_id}".encode("utf-8")
        ct = AESGCM(self.key).encrypt(nonce, plaintext_json, aad)
        RETURN nonce + ct

    FUNCTION export_encrypted_backup(dest_zip: Path):
        // Flush WAL cleanly, copy DB + salt into 0600 zip; refuse if vault is unencrypted
        self.conn.execute("PRAGMA wal_checkpoint(TRUNCATE)")
        write_zip_with_mode_0600(dest_zip, self.db_path)

    FUNCTION cleanup_plain_exports_and_delete_all():
        // Remove any temporary HTML/PDF printouts in DATA_DIR/exports/ and wipe DB + VACUUM
        shutil.rmtree(self.db_path.parent / "exports", ignore_errors=True)
        self.conn.executescript("DELETE FROM profiles; DELETE FROM symptom_logs; DELETE FROM walkthrough_sessions; VACUUM;")
```
