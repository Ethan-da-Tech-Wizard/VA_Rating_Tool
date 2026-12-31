# ==============================================================================
# PROGRAM:       vrt/local_vault.py - AES-256-GCM Encrypted Veteran Local Vault
# PROGRAMMER:    Magi 4 (antigravity)
# LAST MODIFIED: 2026-12-31
# PURPOSE:       Stores veteran profile names, symptom/flare-up logs, and C&P
#                walkthrough sessions strictly locally in SQLite with ALL PHI
#                encrypted using AES-256-GCM (fresh 96-bit nonce + AAD per row),
#                PBKDF2-HMAC-SHA256 key derivation, PRAGMA temp_store = MEMORY,
#                0700/0600 permissions, encrypted zip backup, and 1-click wipe.
# ==============================================================================
"""Encrypted Local SQLite Vault for Veteran Notes & Symptom Logs."""

from __future__ import annotations

import json
import os
from pathlib import Path
import shutil
import sqlite3
from typing import Any, Dict, List, Optional
import zipfile

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC


class VaultAuthError(RuntimeError):
    """Raised when the vault passphrase is invalid or vault metadata is corrupt."""


def _derive_key(passphrase: str, salt: bytes) -> bytes:
    """Derives a 256-bit AES-GCM key via PBKDF2-HMAC-SHA256 (600,000 iterations)."""
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=600_000,
    )
    return kdf.derive(passphrase.encode("utf-8"))


class LocalVault:
    """AES-256-GCM encrypted local SQLite store with zero plaintext PHI columns."""

    def __init__(self, db_path: Path, passphrase: str) -> None:
        """Opens or initializes an encrypted veteran vault.

        Args:
            db_path: Path to veteran_vault.db (dir 0700, file 0600).
            passphrase: Non-empty passphrase protecting all PHI payloads.

        Raises:
            VaultAuthError: If passphrase is empty or fails canary verification.
        """
        if not passphrase or not passphrase.strip():
            raise VaultAuthError("A non-empty passphrase is required to protect your local vault.")
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        try:
            os.chmod(self.db_path.parent, 0o700)
        except OSError:
            pass

        self.conn = sqlite3.connect(self.db_path)
        self.conn.execute("PRAGMA temp_store = MEMORY")
        try:
            os.chmod(self.db_path, 0o600)
        except OSError:
            pass

        self.conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS vault_meta (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS profiles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                payload_enc BLOB NOT NULL
            );
            CREATE TABLE IF NOT EXISTS symptom_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                payload_enc BLOB NOT NULL
            );
            CREATE TABLE IF NOT EXISTS walkthrough_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                payload_enc BLOB NOT NULL
            );
            """
        )

        # Initialize or verify PBKDF2 salt + AES-GCM canary
        salt_row = self.conn.execute("SELECT value FROM vault_meta WHERE key = 'salt_hex'").fetchone()
        canary_row = self.conn.execute("SELECT value FROM vault_meta WHERE key = 'canary_hex'").fetchone()
        if salt_row is None or canary_row is None:
            salt = os.urandom(16)
            self._key = _derive_key(passphrase, salt)
            nonce = os.urandom(12)
            canary_ct = AESGCM(self._key).encrypt(nonce, b"VRT_VAULT_OK", b"vault_meta:canary")
            self.conn.execute("INSERT OR REPLACE INTO vault_meta VALUES ('salt_hex', ?)", (salt.hex(),))
            self.conn.execute("INSERT OR REPLACE INTO vault_meta VALUES ('canary_hex', ?)", ((nonce + canary_ct).hex(),))
            self.conn.commit()
        else:
            salt = bytes.fromhex(salt_row[0])
            self._key = _derive_key(passphrase, salt)
            blob = bytes.fromhex(canary_row[0])
            try:
                plain = AESGCM(self._key).decrypt(blob[:12], blob[12:], b"vault_meta:canary")
                if plain != b"VRT_VAULT_OK":
                    raise VaultAuthError("Invalid vault passphrase.")
            except Exception as exc:
                self.conn.close()
                raise VaultAuthError("Invalid vault passphrase.") from exc

    def _encrypt(self, aad: bytes, data: Dict[str, Any]) -> bytes:
        """Encrypts a JSON payload with a fresh 96-bit nonce and AAD."""
        nonce = os.urandom(12)
        ct = AESGCM(self._key).encrypt(nonce, json.dumps(data).encode("utf-8"), aad)
        return nonce + ct

    def _decrypt(self, aad: bytes, blob: bytes) -> Dict[str, Any]:
        """Decrypts an AES-256-GCM payload."""
        plain = AESGCM(self._key).decrypt(blob[:12], blob[12:], aad)
        return json.loads(plain.decode("utf-8"))

    def add_symptom_log(self, entry: Dict[str, Any]) -> int:
        """Encrypts and stores a symptom/flare-up diary entry."""
        cur = self.conn.execute("INSERT INTO symptom_logs (payload_enc) VALUES (?)", (b"",))
        row_id = int(cur.lastrowid)
        blob = self._encrypt(f"symptom_logs:{row_id}".encode("utf-8"), entry)
        self.conn.execute("UPDATE symptom_logs SET payload_enc = ? WHERE id = ?", (blob, row_id))
        self.conn.commit()
        return row_id

    def list_symptom_logs(self) -> List[Dict[str, Any]]:
        """Decrypts and returns all saved symptom/flare-up entries."""
        rows = self.conn.execute("SELECT id, payload_enc FROM symptom_logs ORDER BY id ASC").fetchall()
        return [self._decrypt(f"symptom_logs:{rid}".encode("utf-8"), blob) for rid, blob in rows]

    def export_encrypted_backup(self, dest_zip: Path) -> Path:
        """Flushes WAL and exports the encrypted SQLite database into a 0600 zip."""
        self.conn.execute("PRAGMA wal_checkpoint(TRUNCATE)")
        self.conn.commit()
        dest_zip.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(dest_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            zf.write(self.db_path, arcname=self.db_path.name)
        try:
            os.chmod(dest_zip, 0o600)
        except OSError:
            pass
        return dest_zip

    def delete_all_user_data(self) -> None:
        """Wipes all encrypted records, temp exports, and VACUUMs SQLite pages."""
        shutil.rmtree(self.db_path.parent / "exports", ignore_errors=True)
        self.conn.executescript(
            """
            DELETE FROM profiles;
            DELETE FROM symptom_logs;
            DELETE FROM walkthrough_sessions;
            VACUUM;
            """
        )
        self.conn.commit()

    def close(self) -> None:
        """Closes the SQLite vault connection."""
        self.conn.close()
