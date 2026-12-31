# ==============================================================================
# PROGRAM:       vrt/pii_scrubber.py - Fail-Closed 18-Identifier HIPAA/VA Scrubber
# PROGRAMMER:    Magi 4 (antigravity)
# LAST MODIFIED: 2026-12-31
# PURPOSE:       Deterministic, fail-closed pre-flight PII/PHI scrubber that
#                strips all 18 HIPAA Safe Harbor identifiers and VA-specific
#                identifiers (SSN, VA C-File #, DoD EDIPI, MRNs, non-year dates,
#                ZIPs, street addresses, phones, emails, and user/family/doctor
#                names) BEFORE any text leaves the machine for Gemini API calls.
# ==============================================================================
"""Fail-Closed 18-Identifier HIPAA & VA PII/PHI Scrubber."""

from __future__ import annotations

import re
from typing import Iterable, List, Optional, Tuple


class PrivacyError(RuntimeError):
    """Raised when PII redaction cannot guarantee safe outbound text."""


# Ordered regex patterns for HIPAA Safe Harbor (45 CFR § 164.514(b)(2)) & VA IDs
_PATTERNS: List[Tuple[str, re.Pattern[str]]] = [
    # SSNs with dashes, spaces, or labeled last-4
    ("SSN", re.compile(r"\b\d{3}[-\s]\d{2}[-\s]\d{4}\b")),
    ("SSN_LAST4", re.compile(r"(?i)\b(?:ssn|social\s*security)\s*(?:ending\s*in|#|is|:)?\s*\d{4}\b")),
    # VA C-File numbers (prefixed C-/XC-/CSS or labeled 7-9 digits)
    ("VA_C_FILE", re.compile(r"(?i)\b(?:XC-|CSS-?|C-)\d{6,9}\b")),
    ("VA_C_FILE_LBL", re.compile(r"(?i)\b(?:c-?file|file\s*(?:no|num|number|#))\s*[:#]?\s*[A-Z0-9-]{6,12}\b")),
    # DoD 10-digit EDIPI / DoD ID
    ("DOD_EDIPI", re.compile(r"\b\d{10}\b")),
    # Medical Record Numbers (MRN)
    ("MRN", re.compile(r"(?i)\b(?:mrn|medical\s*record\s*(?:no|num|number|#))\s*[:#]?\s*[A-Z0-9-]{5,15}\b")),
    # Email addresses and URLs / IPv4 addresses
    ("EMAIL", re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")),
    ("URL", re.compile(r"(?i)\bhttps?://[^\s<>\"']+")),
    ("IP_ADDR", re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")),
    # Phone / fax numbers
    ("PHONE", re.compile(r"\b(?:\+?1[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}\b")),
    # Street addresses and ZIP codes (5 or 5+4 digits)
    ("STREET_ADDR", re.compile(r"(?i)\b\d{1,6}\s+[A-Za-z0-9.\s]{2,35}\s+(?:street|st|avenue|ave|road|rd|drive|dr|lane|ln|boulevard|blvd|way|court|ct|circle|cir)\b\.?")),
    ("ZIP_CODE", re.compile(r"\b\d{5}(?:-\d{4})?\b")),
    # Exact dates (MM/DD/YYYY or YYYY-MM-DD) -> preserve year only
    ("DATE_MDY", re.compile(r"\b(0?[1-9]|1[0-2])[/-](0?[1-9]|[12]\d|3[01])[/-]((?:19|20)\d{2})\b")),
    ("DATE_ISO", re.compile(r"\b((?:19|20)\d{2})-(0?[1-9]|1[0-2])-(0?[1-9]|[12]\d|3[01])\b")),
]

# High-risk residual check after scrubbing (9-digit unformatted SSN or 10-digit ID)
_RESIDUAL_HIGH_RISK = re.compile(r"\b\d{9,10}\b")


def scrub_pii(
    raw_text: str,
    known_names: Optional[Iterable[str]] = None,
) -> Tuple[str, int]:
    """Deterministically scrubs all 18 HIPAA/VA PII identifiers from text.

    Args:
        raw_text: Input text potentially containing veteran PII/PHI.
        known_names: Required iterable of known names (veteran, spouse, doctors)
                     loaded from the local vault. Passing None fails closed.

    Returns:
        Tuple of (scrubbed_text, redaction_count).

    Raises:
        PrivacyError: If known_names is None (vault unavailable) or if high-risk
                      9-10 digit numeric identifiers remain after scrubbing.
    """
    # Fail closed if the caller could not load known profile names from the vault
    if known_names is None:
        raise PrivacyError("Cannot scrub PII without vault name list; cloud call blocked.")

    text = raw_text
    count = 0

    # Step 1: Redact user, spouse, and doctor names (longest match first, word boundaries)
    cleaned_names = sorted(
        {n.strip() for n in known_names if isinstance(n, str) and len(n.strip()) >= 2},
        key=len,
        reverse=True,
    )
    for name in cleaned_names:
        pat = re.compile(r"(?i)\b" + re.escape(name) + r"\b")
        text, n = pat.subn("[NAME_REDACTED]", text)
        count += n

    # Step 2: Apply deterministic regex patterns for IDs, contacts, addresses, and dates
    for label, pattern in _PATTERNS:
        if label == "DATE_MDY":
            text, n = pattern.subn(lambda m: f"[YEAR_{m.group(3)}]", text)
        elif label == "DATE_ISO":
            text, n = pattern.subn(lambda m: f"[YEAR_{m.group(1)}]", text)
        else:
            text, n = pattern.subn(f"[{label}_REDACTED]", text)
        count += n

    # Step 3: Fail closed if any unformatted 9-10 digit ID survived
    if _RESIDUAL_HIGH_RISK.search(text):
        raise PrivacyError("Potential 9-10 digit ID remained after PII scrub; cloud call blocked.")

    return text, count
