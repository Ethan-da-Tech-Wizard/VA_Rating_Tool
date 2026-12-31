#!/usr/bin/env python3
"""
PROGRAM:       vrt/vault.py - Local-Only Encrypted Veteran Vault & Portable Data Store.
PROGRAMMER:    Magi 3 (antigravity)
LAST MODIFIED: 2026-12-31
PURPOSE:       Stores veteran symptom logs, walkthrough answers, and profile notes
               strictly locally in `VRT_Data/veteran_vault.db` (supporting USB
               portable mode via `PORTABLE_MODE.txt`), using `PRAGMA secure_delete = ON`
               and authenticated encryption (`vrt.key_manager.encrypt_blob`) when a
               passphrase is set.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import shutil
import sqlite3
from typing import Any, Dict, List, Optional

from vrt.key_manager import decrypt_blob, encrypt_blob


# Schema for local-only veteran vault (never uploaded or synced to cloud).
VAULT_SCHEMA_SQL = """
PRAGMA secure_delete = ON;
PRAGMA journal_mode = WAL;

CREATE TABLE IF NOT EXISTS vault_meta (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS symptom_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    condition_tag TEXT NOT NULL,
    log_date TEXT NOT NULL,
    pain_score INTEGER NOT NULL,
    flare_up INTEGER NOT NULL,
    notes_enc BLOB NOT NULL
);

CREATE TABLE IF NOT EXISTS walkthrough_sessions (
    session_id TEXT PRIMARY KEY,
    condition_name TEXT NOT NULL,
    answers_enc BLOB NOT NULL,
    updated_at TEXT NOT NULL
);
"""


@dataclass(frozen=True)
class SymptomLogEntry:
    """Decrypted veteran symptom diary entry."""

    id: int
    condition_tag: str
    log_date: str
    pain_score: int
    flare_up: bool
    notes: str


def resolve_data_dir(app_dir: Path, home_dir: Optional[Path] = None) -> Path:
    """Resolve `VRT_Data` beside the app in USB Portable Mode, else in user home.

    Args:
        app_dir: Application root directory.
        home_dir: Optional override for user home directory (testing).

    Returns:
        Path to the local `VRT_Data` directory (created with 0700 if missing).
    """
    if (app_dir / "PORTABLE_MODE.txt").is_file():
        data_dir = app_dir / "VRT_Data"
    else:
        base = home_dir if home_dir is not None else Path.home()
        data_dir = base / "VRT_Data"
    data_dir.mkdir(parents=True, exist_ok=True)
    try:
        os.chmod(data_dir, 0o700)
    except OSError:
        pass
    return data_dir


class LocalVeteranVault:
    """Encrypted local SQLite store for symptom logs and walkthrough sessions."""

    def __init__(self, db_path: Path, passphrase: Optional[str] = None) -> None:
        """Open or initialize the local veteran vault database.

        Args:
            db_path: Path to `veteran_vault.db`.
            passphrase: Optional passphrase; when set, notes/answers are encrypted
                before writing to SQLite and verified on unlock.
        """
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.passphrase = passphrase
        self.conn = sqlite3.connect(str(self.db_path))
        self.conn.executescript(VAULT_SCHEMA_SQL)

        # Store a canary token when passphrase is used so wrong passphrases fail closed.
        if passphrase is not None:
            row = self.conn.execute(
                "SELECT value FROM vault_meta WHERE key = 'canary'"
            ).fetchone()
            if row is None:
                canary = encrypt_blob(b"VRT_VAULT_OK", passphrase).decode("utf-8")
                self.conn.execute(
                    "INSERT INTO vault_meta (key, value) VALUES ('canary', ?)",
                    (canary,),
                )
                self.conn.commit()
            else:
                # Close SQLite handle before raising so Windows temp/vault files never stay locked.
                try:
                    plain = decrypt_blob(row[0].encode("utf-8"), passphrase)
                    if plain != b"VRT_VAULT_OK":
                        raise ValueError("Incorrect vault passphrase.")
                except Exception:
                    self.conn.close()
                    raise

    def close(self) -> None:
        """Close the SQLite vault connection cleanly."""
        self.conn.close()

    def _seal(self, raw_bytes: bytes) -> bytes:
        """Encrypt payload when passphrase is active, else store UTF-8 bytes."""
        if self.passphrase is not None:
            return encrypt_blob(raw_bytes, self.passphrase)
        return raw_bytes

    def _unseal(self, blob: bytes) -> bytes:
        """Decrypt payload when passphrase is active, else return raw bytes."""
        if self.passphrase is not None:
            return decrypt_blob(blob, self.passphrase)
        return blob

    def add_symptom_log(
        self,
        condition_tag: str,
        log_date: str,
        pain_score: int,
        flare_up: bool,
        notes: str,
    ) -> int:
        """Persist a new symptom diary entry locally.

        Args:
            condition_tag: Condition label (e.g. "Left Knee").
            log_date: ISO date string `YYYY-MM-DD`.
            pain_score: Integer 0..10 pain scale.
            flare_up: True if this entry reflects a flare-up day.
            notes: Veteran's own description of symptoms/impact.

        Returns:
            Inserted row ID.
        """
        if pain_score < 0 or pain_score > 10:
            raise ValueError("pain_score must be 0..10")
        sealed = self._seal(notes.encode("utf-8"))
        cur = self.conn.execute(
            """
            INSERT INTO symptom_logs (condition_tag, log_date, pain_score, flare_up, notes_enc)
            VALUES (?, ?, ?, ?, ?)
            """,
            (condition_tag.strip(), log_date.strip(), pain_score, int(flare_up), sealed),
        )
        self.conn.commit()
        return int(cur.lastrowid or 0)

    def list_symptom_logs(self, condition_tag: Optional[str] = None) -> List[SymptomLogEntry]:
        """Load and decrypt symptom diary entries (newest first).

        Args:
            condition_tag: Optional condition filter.

        Returns:
            List of SymptomLogEntry objects.
        """
        if condition_tag:
            rows = self.conn.execute(
                "SELECT id, condition_tag, log_date, pain_score, flare_up, notes_enc "
                "FROM symptom_logs WHERE condition_tag = ? ORDER BY log_date DESC, id DESC",
                (condition_tag.strip(),),
            ).fetchall()
        else:
            rows = self.conn.execute(
                "SELECT id, condition_tag, log_date, pain_score, flare_up, notes_enc "
                "FROM symptom_logs ORDER BY log_date DESC, id DESC"
            ).fetchall()
        return [
            SymptomLogEntry(
                id=r[0],
                condition_tag=r[1],
                log_date=r[2],
                pain_score=r[3],
                flare_up=bool(r[4]),
                notes=self._unseal(r[5]).decode("utf-8"),
            )
            for r in rows
        ]

    def save_walkthrough_session(
        self,
        session_id: str,
        condition_name: str,
        answers: Dict[str, str],
    ) -> None:
        """Save or update a veteran's walkthrough answers locally.

        Args:
            session_id: Unique session identifier.
            condition_name: Plain-English condition name.
            answers: Mapping of `question_id -> veteran_answer_text`.
        """
        now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        sealed = self._seal(json.dumps(answers).encode("utf-8"))
        self.conn.execute(
            """
            INSERT OR REPLACE INTO walkthrough_sessions
                (session_id, condition_name, answers_enc, updated_at)
            VALUES (?, ?, ?, ?)
            """,
            (session_id, condition_name, sealed, now_iso),
        )
        self.conn.commit()

    def load_walkthrough_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Load and decrypt a saved walkthrough session by ID."""
        row = self.conn.execute(
            "SELECT condition_name, answers_enc, updated_at FROM walkthrough_sessions WHERE session_id = ?",
            (session_id,),
        ).fetchone()
        if row is None:
            return None
        answers = json.loads(self._unseal(row[1]).decode("utf-8"))
        return {
            "session_id": session_id,
            "condition_name": row[0],
            "answers": answers,
            "updated_at": row[2],
        }

    def export_backup(self, dest_dir: Path) -> Path:
        """Checkpoint SQLite WAL and copy the local vault to a user-chosen backup folder.

        Args:
            dest_dir: Target folder (e.g. USB backup drive).

        Returns:
            Path to the created backup `.db` file.
        """
        dest_dir.mkdir(parents=True, exist_ok=True)
        self.conn.execute("PRAGMA wal_checkpoint(TRUNCATE);")
        stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
        backup_path = dest_dir / f"veteran_vault_backup_{stamp}.db"
        shutil.copy2(self.db_path, backup_path)
        return backup_path
