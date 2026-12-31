# ==============================================================================
# PROGRAM:       vrt/api_keys.py - Encrypted Multi-Key Gemini API Manager
# PROGRAMMER:    Magi 4 (antigravity)
# LAST MODIFIED: 2026-12-31
# PURPOSE:       Manages user-supplied Gemini API keys strictly locally in an
#                AES-256-GCM encrypted keystore (keys.enc, chmod 0600) with
#                PBKDF2-HMAC-SHA256 key derivation. Supports adding, labeling,
#                testing, saving without testing (when offline), switching, and
#                deleting keys, with zero secrets ever written to Git.
# ==============================================================================
"""Local Encrypted Multi-Key Gemini API Key Manager."""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
import os
from pathlib import Path
import re
from typing import Callable, Dict, List, Literal, Optional
import urllib.error
import urllib.request

from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes

KeyTier = Literal["free", "paid"]
_GEMINI_KEY_RE = re.compile(r"^AIza[0-9A-Za-z_-]{16,}$")


@dataclass(frozen=True)
class KeyEntry:
    """Public metadata for a stored API key (never exposes the full secret)."""

    key_id: str
    label: str
    tier: KeyTier
    last4: str
    active: bool = False


@dataclass(frozen=True)
class KeyActionResult:
    """Result of adding, testing, or switching a Gemini API key."""

    ok: bool
    message: str
    key_id: Optional[str] = None
    can_save_untested: bool = False


def clean_pasted_key(raw_input: str) -> str:
    """Strips quotes, whitespace, and 'GEMINI_API_KEY=' prefixes from pasted keys.

    Args:
        raw_input: Raw text pasted by a veteran or helper.

    Returns:
        Cleaned API key string.
    """
    text = raw_input.strip().strip('"').strip("'").strip()
    if "=" in text and text.split("=", 1)[0].strip().upper() in {"GEMINI_API_KEY", "GOOGLE_API_KEY", "API_KEY"}:
        text = text.split("=", 1)[1].strip().strip('"').strip("'")
    return text


def _derive_aes_key(passphrase: str, salt: bytes) -> bytes:
    """Derives a 256-bit AES-GCM key via PBKDF2-HMAC-SHA256 (600,000 iterations)."""
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=600_000,
    )
    return kdf.derive(passphrase.encode("utf-8"))


def test_gemini_key_live(api_key: str, timeout: int = 8) -> KeyActionResult:
    """Pings Google AI models endpoint to verify a Gemini key in plain English.

    Args:
        api_key: Candidate Gemini API key.
        timeout: HTTP timeout in seconds.

    Returns:
        KeyActionResult with plain-English diagnostics on 401/403/429/network errors.
    """
    import certifi
    import ssl

    url = f"https://generativelanguage.googleapis.com/v1beta/models?key={api_key}"
    req = urllib.request.Request(url, headers={"User-Agent": "VA_Rating_Tool/1.0"})
    ctx = ssl.create_default_context(cafile=certifi.where())
    try:
        with urllib.request.urlopen(req, context=ctx, timeout=timeout) as resp:
            ctype = (resp.headers.get("Content-Type") or "").lower()
            if "json" not in ctype:
                return KeyActionResult(
                    ok=False,
                    message="Wi-Fi sign-in page or captive portal blocked the check. You can save without testing.",
                    can_save_untested=True,
                )
            return KeyActionResult(ok=True, message="Key connected and ready!")
    except urllib.error.HTTPError as exc:
        if exc.code in {401, 403}:
            return KeyActionResult(ok=False, message="Google rejected this key (401/403). Check that you copied all of it.")
        if exc.code == 429:
            return KeyActionResult(ok=False, message="This key reached its rate limit (429). Try a backup key or wait.")
        return KeyActionResult(ok=False, message=f"Google returned HTTP {exc.code}.", can_save_untested=True)
    except Exception:
        return KeyActionResult(
            ok=False,
            message="No internet connection to test right now. You can save without testing.",
            can_save_untested=True,
        )


class APIKeyStore:
    """Encrypted local multi-key store (keys.enc) with zero-secret Git hygiene."""

    def __init__(self, store_path: Path, passphrase: str = "vrt-local-device-key") -> None:
        """Initializes or opens an encrypted keys.enc store.

        Args:
            store_path: Path to keys.enc (parent dir gets 0700, file gets 0600).
            passphrase: User or device-local passphrase for AES-256-GCM encryption.
        """
        self.store_path = store_path
        self._passphrase = passphrase
        self.store_path.parent.mkdir(parents=True, exist_ok=True)
        try:
            os.chmod(self.store_path.parent, 0o700)
        except OSError:
            pass

    def _load_payload(self) -> Dict[str, object]:
        """Decrypts keys.enc or returns an empty keystore structure."""
        if not self.store_path.is_file():
            return {"active_key_id": None, "keys": {}}
        blob = self.store_path.read_bytes()
        if len(blob) < 28:
            raise ValueError("Corrupt keys.enc keystore.")
        salt, nonce, ct = blob[:16], blob[16:28], blob[28:]
        aes = AESGCM(_derive_aes_key(self._passphrase, salt))
        plaintext = aes.decrypt(nonce, ct, b"vrt:keys.enc:v1")
        return json.loads(plaintext.decode("utf-8"))

    def _save_payload(self, payload: Dict[str, object]) -> None:
        """Encrypts and atomically writes keys.enc with 0600 permissions."""
        salt = os.urandom(16)
        nonce = os.urandom(12)
        aes = AESGCM(_derive_aes_key(self._passphrase, salt))
        ct = aes.encrypt(nonce, json.dumps(payload).encode("utf-8"), b"vrt:keys.enc:v1")
        tmp = self.store_path.with_suffix(".tmp")
        tmp.write_bytes(salt + nonce + ct)
        tmp.replace(self.store_path)
        try:
            os.chmod(self.store_path, 0o600)
        except OSError:
            pass

    def add_key(
        self,
        raw_key: str,
        *,
        label: str = "My Gemini Key",
        tier: KeyTier = "free",
        test_now: bool = True,
        tester: Callable[[str], KeyActionResult] = test_gemini_key_live,
    ) -> KeyActionResult:
        """Validates, optionally tests, and saves a Gemini API key locally."""
        cleaned = clean_pasted_key(raw_key)
        if not _GEMINI_KEY_RE.match(cleaned):
            return KeyActionResult(
                ok=False,
                message="That does not look like a Gemini key (it should start with AIza).",
            )
        if test_now:
            res = tester(cleaned)
            if not res.ok:
                return res

        key_id = hashlib.sha256(cleaned.encode("utf-8")).hexdigest()[:8]
        payload = self._load_payload()
        keys: Dict[str, Dict[str, str]] = payload["keys"]  # type: ignore[assignment]
        keys[key_id] = {
            "label": label.strip() or "My Gemini Key",
            "tier": tier,
            "key": cleaned,
            "last4": cleaned[-4:],
        }
        payload["active_key_id"] = key_id
        self._save_payload(payload)
        return KeyActionResult(ok=True, message=f"Saved key ending in ...{cleaned[-4:]}.", key_id=key_id)

    def list_keys(self) -> List[KeyEntry]:
        """Lists stored keys with masked secrets (last 4 characters only)."""
        payload = self._load_payload()
        active_id = payload.get("active_key_id")
        keys: Dict[str, Dict[str, str]] = payload["keys"]  # type: ignore[assignment]
        return [
            KeyEntry(
                key_id=kid,
                label=meta["label"],
                tier=meta["tier"],  # type: ignore[arg-type]
                last4=meta["last4"],
                active=(kid == active_id),
            )
            for kid, meta in keys.items()
        ]

    def get_active_key(self) -> Optional[str]:
        """Returns the currently active decrypted Gemini API key, or None."""
        payload = self._load_payload()
        active_id = payload.get("active_key_id")
        keys: Dict[str, Dict[str, str]] = payload["keys"]  # type: ignore[assignment]
        if active_id and active_id in keys:
            return keys[active_id]["key"]
        return None

    def switch_key(self, key_id: str) -> bool:
        """Switches the active key by key_id."""
        payload = self._load_payload()
        keys: Dict[str, Dict[str, str]] = payload["keys"]  # type: ignore[assignment]
        if key_id not in keys:
            return False
        payload["active_key_id"] = key_id
        self._save_payload(payload)
        return True

    def delete_key(self, key_id: str) -> bool:
        """Deletes a stored key by key_id."""
        payload = self._load_payload()
        keys: Dict[str, Dict[str, str]] = payload["keys"]  # type: ignore[assignment]
        if key_id not in keys:
            return False
        del keys[key_id]
        if payload.get("active_key_id") == key_id:
            payload["active_key_id"] = next(iter(keys), None)
        self._save_payload(payload)
        return True
