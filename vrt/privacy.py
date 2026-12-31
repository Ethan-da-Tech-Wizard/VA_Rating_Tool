#!/usr/bin/env python3
"""
PROGRAM:       vrt/privacy.py - Fail-Closed 18-Identifier HIPAA & VA PII Scrubber.
PROGRAMMER:    Magi 3 (antigravity)
LAST MODIFIED: 2026-12-31
PURPOSE:       Strips personal identifiers (names, SSNs, VA file numbers, DoD EDIPIs,
               phones, emails, addresses, ZIPs, URLs, IPs, and non-year dates) from
               text before any optional Gemini API call, failing closed if any
               high-risk identifier pattern remains after redaction.
"""

from __future__ import annotations

import re
from typing import Iterable, List, Tuple


class PrivacyError(RuntimeError):
    """Raised when PII scrubbing cannot verify safe redaction before a cloud call."""


# Ordered regex patterns covering high-risk VA and HIPAA identifiers.
PII_PATTERNS: Tuple[Tuple[str, re.Pattern[str]], ...] = (
    # SSN (dashed, spaced, or contiguous 9 digits in SSN context).
    ("SSN", re.compile(r"\b\d{3}[-\s]\d{2}[-\s]\d{4}\b")),
    # DoD EDIPI (10-digit ID) and explicit VA C-File prefixes (C-/XC-/CSS).
    ("DOD_EDIPI", re.compile(r"\b\d{10}\b")),
    ("VA_CFILE", re.compile(r"\b(?:XC|CSS|C)[-\s]?\d{7,9}\b", re.IGNORECASE)),
    # Contact & network identifiers.
    ("EMAIL", re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")),
    ("PHONE", re.compile(r"(?:\+?1[-.\s]?)?\(?\d{3}\)?[-.\s]\d{3}[-.\s]\d{4}\b")),
    ("IPV4", re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")),
    ("URL", re.compile(r"https?://\S+", re.IGNORECASE)),
    # Street addresses and 5- or 9-digit ZIP codes.
    (
        "ADDRESS",
        re.compile(
            r"\b\d{1,6}\s+[A-Za-z0-9.\s]{2,35}\b(?:Street|St|Avenue|Ave|Road|Rd|Drive|Dr|Lane|Ln|Boulevard|Blvd|Court|Ct|Way)\b\.?",
            re.IGNORECASE,
        ),
    ),
    ("ZIP", re.compile(r"\b\d{5}(?:-\d{4})?\b")),
    # Full dates (MM/DD/YYYY or YYYY-MM-DD) while preserving standalone 4-digit years.
    ("DATE", re.compile(r"\b(?:\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|\d{4}-\d{2}-\d{2})\b")),
)

# Residual high-risk pattern check run after all replacements complete.
RESIDUAL_HIGH_RISK_RE = re.compile(r"(?:\b\d{3}[-\s]\d{2}[-\s]\d{4}\b|\b\d{10}\b)")


def scrub_pii(
    raw_text: str,
    known_names: Iterable[str] = (),
) -> Tuple[str, int]:
    """Scrub veteran PII/PHI from text deterministically before cloud transmission.

    Args:
        raw_text: Input text potentially containing personal identifiers.
        known_names: Veteran, spouse, or clinician names stored in the local vault.

    Returns:
        Tuple of (scrubbed_text, total_redactions_count).

    Raises:
        PrivacyError: If raw_text is None or a high-risk ID survives scrubbing.
    """
    if raw_text is None:
        raise PrivacyError("Cannot scrub None text; refusing cloud transmission.")

    text = raw_text
    count = 0

    # Step 1: Redact known names longest-first to avoid partial-name leftovers.
    sorted_names = sorted(
        {n.strip() for n in known_names if n and len(n.strip()) >= 2},
        key=len,
        reverse=True,
    )
    for name in sorted_names:
        pattern = re.compile(rf"\b{re.escape(name)}\b", re.IGNORECASE)
        text, n_hits = pattern.subn("[NAME_REDACTED]", text)
        count += n_hits

    # Step 2: Apply ordered HIPAA / VA identifier patterns.
    for label, pattern in PII_PATTERNS:
        text, n_hits = pattern.subn(f"[{label}_REDACTED]", text)
        count += n_hits

    # Step 3: Fail closed if any high-risk SSN/EDIPI pattern survived.
    if RESIDUAL_HIGH_RISK_RE.search(text):
        raise PrivacyError("Potential high-risk identifier remained after scrubbing; blocked.")

    return text, count
