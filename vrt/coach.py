#!/usr/bin/env python3
"""
PROGRAM:       vrt/coach.py - Citation-Locked Gemini Coach & Deterministic Offline Fallback.
PROGRAMMER:    Magi 3 (antigravity)
LAST MODIFIED: 2026-12-31
PURPOSE:       Implements the grounded Gemini 3.8 Flash exam-prep coach with:
                 - Fail-closed 18-identifier PII scrubbing via `vrt.privacy.scrub_pii`.
                 - Free-Tier privacy gate (refuses personal symptom text on Free Tier).
                 - Deterministic `verify_grounded_response` rejecting empty citations,
                   unknown `chunk_id`s, unquoted claims, or invented CFR/DC numbers.
                 - Clean deterministic offline fallback when offline or no API key exists.
"""

from __future__ import annotations

from dataclasses import dataclass
import json
import re
from typing import Any, Callable, Dict, Iterable, List, Optional

from vrt.privacy import scrub_pii
from vrt.rag import CorpusChunk


# Standard 38 CFR § 14.629 educational boundary disclaimer injected deterministically.
HARDCODED_DISCLAIMER = (
    "Educational self-help only (38 CFR § 14.629). VRT is NOT a VA-accredited "
    "representative, lawyer, or doctor, and does not file claims. Free accredited VSO "
    "help: https://www.va.gov/ogc/apps/accreditation/index.asp"
)

# Default Gemini model locked by docs/10 and docs/16.
DEFAULT_GEMINI_MODEL = "gemini-3.8-flash"

# Regexes to detect CFR sections and 4-digit DCs in generated prose.
CFR_REF_RE = re.compile(r"(?:38\s+CFR\s*§?\s*\d+\.\d+[a-z]?)", re.IGNORECASE)
DC_NUM_RE = re.compile(r"\bDC\s+(\d{4})\b", re.IGNORECASE)


@dataclass(frozen=True)
class CitedQuote:
    """Pairs a retrieved chunk_id with a verbatim substring from that chunk."""

    chunk_id: str
    quote: str


@dataclass
class CoachResponse:
    """Structured exam-prep response returned to the accessible UI."""

    plain_english_summary: str
    what_examiner_checks: List[str]
    how_to_describe_truthfully: List[str]
    common_pitfalls: List[str]
    cited_chunk_ids: List[str]
    paired_quotes: List[CitedQuote]
    disclaimer: str = HARDCODED_DISCLAIMER
    offline_fallback_used: bool = False


def _normalize_ws(text: str) -> str:
    """Collapse whitespace and lowercase for deterministic substring verification.

    Args:
        text: Raw prose or chunk text.

    Returns:
        Normalized single-space lowercase string.
    """
    return re.sub(r"\s+", " ", text or "").strip().lower()


def contains_unverified_cfr_or_dc(
    prose: str,
    allowed_texts: Iterable[str],
) -> bool:
    """Check whether generated prose cites any CFR section or DC absent from sources.

    Args:
        prose: Combined text produced by the LLM.
        allowed_texts: Iterable of retrieved chunk contents and cfr_refs.

    Returns:
        True if an unverified CFR or DC reference appears; False if all are grounded.
    """
    corpus_blob = _normalize_ws(" ".join(allowed_texts))
    for match in CFR_REF_RE.findall(prose):
        # Extract numeric section token (e.g. "4.59" from "38 CFR § 4.59").
        sec_m = re.search(r"(\d+\.\d+[a-z]?)", match)
        # 4.13 must not pass just because the source says 4.130.
        if sec_m and not _token_is_present(sec_m.group(1).lower(), corpus_blob):
            return True
    for dc in DC_NUM_RE.findall(prose):
        if not _token_is_present(dc, corpus_blob):
            return True
    return False


def _token_is_present(token: str, blob: str) -> bool:
    """Return True only when the section or code stands alone in the source.

    Args:
        token: A section such as 4.130, or a four-digit diagnostic code.
        blob: Normalized source text.

    Returns:
        Whether the token is present and is not only a prefix of a longer number.
    """
    return re.search(rf"(?<![\d.]){re.escape(token)}(?![\d.a-z])", blob) is not None


def verify_grounded_response(
    resp: CoachResponse,
    chunks: List[CorpusChunk],
) -> bool:
    """Deterministically verify that every citation and quote exists in retrieved chunks.

    Args:
        resp: Parsed CoachResponse from Gemini.
        chunks: Retrieved CorpusChunk objects passed in the prompt.

    Returns:
        True only when >=1 valid chunk_id, >=1 valid >=20-char quote, and zero
        invented CFR/DC citations are verified.
    """
    # Reject empty citation lists so LLM cannot bypass verification vacuously.
    if not resp.cited_chunk_ids or not resp.paired_quotes:
        return False

    chunk_map = {c.chunk_id: _normalize_ws(c.content) for c in chunks}
    allowed_sources = [f"{c.cfr_ref} {c.title} {c.content}" for c in chunks]

    # Loop through retrieved chunks and verify every cited ID and quote.
    for cid in resp.cited_chunk_ids:
        if cid not in chunk_map:
            return False

    # Confirm each paired quote is >= 20 chars and appears verbatim inside its cited chunk.
    for pair in resp.paired_quotes:
        if pair.chunk_id not in chunk_map:
            return False
        if len(pair.quote.strip()) < 20:
            return False
        if _normalize_ws(pair.quote) not in chunk_map[pair.chunk_id]:
            return False

    # Verify prose does not invent CFR sections or Diagnostic Codes outside retrieved sources.
    all_prose = " ".join([
        resp.plain_english_summary,
        *resp.what_examiner_checks,
        *resp.how_to_describe_truthfully,
        *resp.common_pitfalls,
    ])
    if contains_unverified_cfr_or_dc(all_prose, allowed_sources):
        return False

    return True


def build_deterministic_offline_response(
    chunks: List[CorpusChunk],
    notice: str = "",
) -> CoachResponse:
    """Build a verified non-AI exam-prep response directly from local SQLite chunks.

    Args:
        chunks: Retrieved CorpusChunk objects from `vrt.rag.search_corpus`.
        notice: Optional plain-English status banner explaining offline/fallback mode.

    Returns:
        CoachResponse grounded 100% in local regulatory text.
    """
    summary = notice or (
        "Showing official VA rules and exam checklists directly from your local library."
    )
    checks = [f"{c.cfr_ref}: {c.title}" for c in chunks] or [
        "No matching VA rules found yet. Try plain words like 'knee pain' or 'ringing in ears'."
    ]
    return CoachResponse(
        plain_english_summary=summary,
        what_examiner_checks=checks,
        how_to_describe_truthfully=[
            "Describe your worst days and flare-ups honestly, not just how you feel right now.",
            "During joint range-of-motion checks, stop moving when pain begins and tell the examiner.",
        ],
        common_pitfalls=[
            "Saying 'I am fine' out of habit when greeted at the start of the appointment.",
        ],
        cited_chunk_ids=[c.chunk_id for c in chunks],
        paired_quotes=[],
        disclaimer=HARDCODED_DISCLAIMER,
        offline_fallback_used=True,
    )


def _call_google_genai(
    api_key: str,
    model_id: str,
    prompt: str,
) -> Dict[str, Any]:
    """Invoke the official `google-genai` SDK returning structured JSON.

    Args:
        api_key: User-supplied Gemini API key.
        model_id: Gemini model identifier (e.g. `gemini-3.8-flash`).
        prompt: Scrubbed prompt containing numbered `[SOURCES]`.

    Returns:
        Parsed JSON dictionary matching CoachResponse fields.
    """
    from google import genai  # type: ignore[import-not-found]
    from google.genai import types  # type: ignore[import-not-found]

    client = genai.Client(api_key=api_key)
    response = client.models.generate_content(
        model=model_id,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            temperature=0.1,
        ),
    )
    return json.loads(response.text or "{}")


def ask_gemini_coach(
    question: str,
    chunks: List[CorpusChunk],
    api_key: Optional[str] = None,
    key_tier: str = "free",
    known_names: Iterable[str] = (),
    symptom_notes: Optional[str] = None,
    model_id: str = DEFAULT_GEMINI_MODEL,
    llm_caller: Optional[Callable[[str, str, str], Dict[str, Any]]] = None,
) -> CoachResponse:
    """Run the citation-locked Gemini exam-prep coach with fail-closed privacy & fallback.

    Args:
        question: Veteran's plain-English question.
        chunks: Retrieved local CorpusChunk objects to ground the answer.
        api_key: Optional user Gemini API key (None -> deterministic offline fallback).
        key_tier: `"free"` or `"paid"`. Free tier refuses personal `symptom_notes`.
        known_names: Veteran/family/doctor names to strip before cloud transmission.
        symptom_notes: Optional personal symptom text (blocked on Free Tier).
        model_id: Gemini model identifier (default: `gemini-3.8-flash`).
        llm_caller: Optional injectable callable for deterministic unit testing.

    Returns:
        Verified CoachResponse (either grounded Gemini output or deterministic fallback).
    """
    # Return early with friendly guidance when no local corpus chunks matched.
    if not chunks:
        return build_deterministic_offline_response(
            [], notice="No matching VA rules found for that query."
        )

    # Return deterministic offline rules when no API key is configured.
    if not api_key:
        return build_deterministic_offline_response(
            chunks,
            notice=(
                "The helper needs the internet and a key. Gemini does not run on this computer. "
                "Showing the saved rules instead."
            ),
        )

    # A cloud call with no name list can send a veteran's name. Stay on the saved rules.
    if not any(str(name).strip() for name in known_names):
        return build_deterministic_offline_response(
            chunks,
            notice=(
                "The helper needs the name list on this computer before it can call Google. "
                "Gemini does not run on this computer. Showing the saved rules instead."
            ),
        )

    # Privacy gate: Free Tier must never receive personal symptom/journal text.
    effective_notes = ""
    tier_notice = ""
    if symptom_notes and key_tier.lower() != "paid":
        tier_notice = " (Personal notes kept local on Free Tier.)"
    elif symptom_notes:
        effective_notes, _ = scrub_pii(symptom_notes, known_names=known_names)

    clean_q, _ = scrub_pii(question, known_names=known_names)
    sources_block = "\n\n".join(
        f"[{c.chunk_id}] ({c.cfr_ref} - {c.title})\n{c.content[:1500]}"
        for c in chunks
    )
    prompt = (
        "You are an educational VA C&P exam prep coach (38 CFR § 14.629). "
        "Never give legal advice, predict ratings, or tell the veteran to exaggerate. "
        "Write at an 8th-grade reading level. Cite ONLY chunk_ids from [SOURCES] and include "
        "verbatim quotes >= 20 chars.\n\n"
        f"[QUESTION]\n{clean_q}\n{effective_notes}\n\n[SOURCES]\n{sources_block}"
    )

    caller = llm_caller or _call_google_genai
    for _attempt in (1, 2):
        try:
            raw = caller(api_key, model_id, prompt)
            quotes = [
                CitedQuote(chunk_id=str(q.get("chunk_id", "")), quote=str(q.get("quote", "")))
                for q in raw.get("paired_quotes", [])
                if isinstance(q, dict)
            ]
            candidate = CoachResponse(
                plain_english_summary=str(raw.get("plain_english_summary", "")) + tier_notice,
                what_examiner_checks=[str(x) for x in raw.get("what_examiner_checks", [])],
                how_to_describe_truthfully=[str(x) for x in raw.get("how_to_describe_truthfully", [])],
                common_pitfalls=[str(x) for x in raw.get("common_pitfalls", [])],
                cited_chunk_ids=[str(x) for x in raw.get("cited_chunk_ids", [])],
                paired_quotes=quotes,
                disclaimer=HARDCODED_DISCLAIMER,
                offline_fallback_used=False,
            )
            if verify_grounded_response(candidate, chunks):
                return candidate
        except Exception:
            break

    # Fall back safely to deterministic local chunks if API errors or citations fail.
    return build_deterministic_offline_response(
        chunks, notice="Cloud AI unavailable or unverified; showing official VA rules directly."
    )
