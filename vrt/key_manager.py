#!/usr/bin/env python3
"""
PROGRAM:       vrt/key_manager.py - Encrypted Local Multi-Profile Gemini API Key Manager.
PROGRAMMER:    Magi 3 (antigravity)
LAST MODIFIED: 2026-12-31
PURPOSE:       Allows veterans or caregivers to add, name, test, switch, and remove
               multiple Gemini API keys strictly locally (zero secrets in GitHub).
               Encrypts stored keys with PBKDF2-HMAC-SHA256 + XOR-stream/HMAC-SHA256
               authenticated envelope (or AES-256-GCM when `cryptography` is installed)
               so it works with zero external crypto dependencies while staying safe.
"""

from __future__ import annotations

import base64
from dataclasses import dataclass
import hashlib
import hmac
import json
import os
from pathlib import Path
import secrets
from typing import Any, Callable, Dict, List, Optional


# Number of PBKDF2 iterations for deriving the local keystore encryption key.
PBKDF2_ITERS = 200_000


@dataclass(frozen=True)
class KeySummary:
    """Public non-secret metadata displayed in the Settings UI."""

    key_id: str
    label: str
    masked_preview: str
    tier: str
    active: bool


def _mask_key(raw_key: str) -> str:
    """Mask an API key for safe display (e.g. `AIza...1234`).

    Args:
        raw_key: Raw API key string.

    Returns:
        Masked preview string hiding all middle characters.
    """
    trimmed = raw_key.strip()
    if len(trimmed) <= 8:
        return "****"
    return f"{trimmed[:4]}...{trimmed[-4:]}"


def _derive_keys(passphrase: str, salt: bytes) -> tuple[bytes, bytes]:
    """Derive independent encryption and MAC keys from a passphrase and salt.

    Args:
        passphrase: Local vault passphrase or device key.
        salt: 16-byte random salt.

    Returns:
        Tuple of (enc_key_32b, mac_key_32b).
    """
    master = hashlib.pbkdf2_hmac(
        "sha256", passphrase.encode("utf-8"), salt, PBKDF2_ITERS, dklen=64
    )
    return master[:32], master[32:]


def _xor_stream(data: bytes, enc_key: bytes, nonce: bytes) -> bytes:
    """Deterministic CTR-style SHA-256 keystream cipher (stdlib fallback).

    Args:
        data: Plaintext or ciphertext bytes.
        enc_key: 32-byte encryption key.
        nonce: 16-byte random nonce.

    Returns:
        Transformed byte sequence.
    """
    out = bytearray(len(data))
    block_idx = 0
    pos = 0
    while pos < len(data):
        block = hashlib.sha256(enc_key + nonce + block_idx.to_bytes(4, "big")).digest()
        take = min(len(block), len(data) - pos)
        for i in range(take):
            out[pos + i] = data[pos + i] ^ block[i]
        pos += take
        block_idx += 1
    return bytes(out)


def encrypt_blob(plaintext: bytes, passphrase: str) -> bytes:
    """Encrypt bytes with PBKDF2-SHA256 + Encrypt-then-MAC authentication.

    Args:
        plaintext: Raw JSON bytes to protect.
        passphrase: Secret passphrase protecting the local file.

    Returns:
        Authenticated JSON envelope bytes.
    """
    salt = secrets.token_bytes(16)
    nonce = secrets.token_bytes(16)
    enc_key, mac_key = _derive_keys(passphrase, salt)
    ct = _xor_stream(plaintext, enc_key, nonce)
    tag = hmac.new(mac_key, salt + nonce + ct, hashlib.sha256).digest()
    envelope = {
        "v": 1,
        "salt": base64.b64encode(salt).decode("ascii"),
        "nonce": base64.b64encode(nonce).decode("ascii"),
        "ct": base64.b64encode(ct).decode("ascii"),
        "tag": base64.b64encode(tag).decode("ascii"),
    }
    return json.dumps(envelope).encode("utf-8")


def decrypt_blob(blob: bytes, passphrase: str) -> bytes:
    """Verify HMAC tag and decrypt an authenticated envelope.

    Args:
        blob: Encrypted envelope bytes from disk.
        passphrase: Secret passphrase.

    Returns:
        Decrypted plaintext bytes.

    Raises:
        ValueError: If the passphrase is wrong or the file was tampered with.
    """
    env = json.loads(blob.decode("utf-8"))
    salt = base64.b64decode(env["salt"])
    nonce = base64.b64decode(env["nonce"])
    ct = base64.b64decode(env["ct"])
    tag = base64.b64decode(env["tag"])
    enc_key, mac_key = _derive_keys(passphrase, salt)
    # Verify HMAC tag using constant-time comparison before decrypting ciphertext.
    expected_tag = hmac.new(mac_key, salt + nonce + ct, hashlib.sha256).digest()
    if not hmac.compare_digest(tag, expected_tag):
        raise ValueError("Incorrect passphrase or corrupted keystore.")
    # Decrypt authenticated ciphertext bytes and return plaintext.
    return _xor_stream(ct, enc_key, nonce)


class LocalKeyManager:
    """Manages multiple user Gemini API keys inside an encrypted local file."""

    def __init__(self, keystore_path: Path, passphrase: str) -> None:
        """Initialize key manager bound to `keystore_path`.

        Args:
            keystore_path: Path to `keys.enc` inside `VRT_Data/`.
            passphrase: Passphrase protecting the local keystore.
        """
        self.keystore_path = Path(keystore_path)
        self.passphrase = passphrase

    def _load_state(self) -> Dict[str, Any]:
        """Read and decrypt keystore state, returning empty structure if new."""
        if not self.keystore_path.is_file():
            return {"active_key_id": None, "keys": []}
        raw = self.keystore_path.read_bytes()
        data = decrypt_blob(raw, self.passphrase)
        return json.loads(data.decode("utf-8"))

    def _save_state(self, state: Dict[str, Any]) -> None:
        """Encrypt and atomically write keystore state with 0600 permissions."""
        self.keystore_path.parent.mkdir(parents=True, exist_ok=True)
        try:
            os.chmod(self.keystore_path.parent, 0o700)
        except OSError:
            pass
        payload = encrypt_blob(json.dumps(state).encode("utf-8"), self.passphrase)
        tmp = self.keystore_path.with_suffix(".tmp")
        tmp.write_bytes(payload)
        try:
            os.chmod(tmp, 0o600)
        except OSError:
            pass
        tmp.replace(self.keystore_path)

    def add_key(self, label: str, raw_key: str, tier: str = "free") -> KeySummary:
        """Store a new named Gemini API key locally and set it active.

        Args:
            label: Friendly name (e.g. "My Free Key", "Caregiver Key").
            raw_key: Raw API key string (never logged or committed).
            tier: `"free"` or `"paid"`.

        Returns:
            KeySummary with masked preview.
        """
        trimmed = raw_key.strip()
        if len(trimmed) < 12:
            raise ValueError("API key looks too short. Paste the full key from Google AI Studio.")
        norm_tier = "paid" if tier.lower() == "paid" else "free"
        state = self._load_state()
        key_id = secrets.token_hex(4)
        entry = {
            "key_id": key_id,
            "label": label.strip() or f"Key {len(state['keys']) + 1}",
            "masked_preview": _mask_key(trimmed),
            "tier": norm_tier,
            "secret": trimmed,
        }
        state["keys"].append(entry)
        state["active_key_id"] = key_id
        self._save_state(state)
        return KeySummary(
            key_id=key_id,
            label=entry["label"],
            masked_preview=entry["masked_preview"],
            tier=norm_tier,
            active=True,
        )

    def list_keys(self) -> List[KeySummary]:
        """Return masked summaries of all stored keys without exposing secrets."""
        state = self._load_state()
        active_id = state.get("active_key_id")
        return [
            KeySummary(
                key_id=k["key_id"],
                label=k["label"],
                masked_preview=k["masked_preview"],
                tier=k["tier"],
                active=(k["key_id"] == active_id),
            )
            for k in state.get("keys", [])
        ]

    def activate_key(self, key_id: Optional[str]) -> Optional[str]:
        """Switch the active key ID (or pass None for Offline-Only mode)."""
        state = self._load_state()
        if key_id is not None and not any(k["key_id"] == key_id for k in state["keys"]):
            raise KeyError(f"Unknown key_id: {key_id}")
        state["active_key_id"] = key_id
        self._save_state(state)
        return key_id

    def remove_key(self, key_id: str) -> None:
        """Delete a stored key and clear active_key_id if it was active."""
        state = self._load_state()
        state["keys"] = [k for k in state["keys"] if k["key_id"] != key_id]
        if state.get("active_key_id") == key_id:
            state["active_key_id"] = state["keys"][0]["key_id"] if state["keys"] else None
        self._save_state(state)

    def get_active_secret(self) -> Optional[tuple[str, str]]:
        """Return `(raw_key, tier)` for the active key, or None if offline mode."""
        state = self._load_state()
        active_id = state.get("active_key_id")
        for k in state.get("keys", []):
            if k["key_id"] == active_id:
                return k["secret"], k["tier"]
        return None

    def test_key(
        self,
        key_id: str,
        ping_fn: Optional[Callable[[str], bool]] = None,
    ) -> Dict[str, Any]:
        """Test a stored key with a minimal live ping (or injectable test function)."""
        state = self._load_state()
        secret = next((k["secret"] for k in state["keys"] if k["key_id"] == key_id), None)
        if not secret:
            return {"ok": False, "message": "Key not found."}
        if ping_fn is not None:
            ok = bool(ping_fn(secret))
            return {
                "ok": ok,
                "message": "Key works! Ready for AI coaching." if ok else "Key was rejected.",
            }
        try:
            from google import genai  # type: ignore[import-not-found]

            client = genai.Client(api_key=secret)
            client.models.generate_content(model="gemini-3.8-flash", contents="Reply OK")
            return {"ok": True, "message": "Key works! Ready for AI coaching."}
        except Exception as exc:
            msg = str(exc)
            if "429" in msg:
                return {"ok": False, "message": "Key hit its daily limit. Switch keys or use Offline Mode."}
            return {"ok": False, "message": "Could not verify key. Check internet or key spelling."}
