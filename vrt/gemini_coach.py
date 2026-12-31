# ==============================================================================
# PROGRAM:       vrt/gemini_coach.py - Citation-Locked Gemini Coach & Fallback
# PROGRAMMER:    Magi 4 (antigravity)
# LAST MODIFIED: 2026-12-31
# PURPOSE:       Provides plain-English, citation-locked C&P exam coaching
#                using the Gemini API (online only) with:
#                - Mandatory fail-closed 18-ID PII scrubbing before any call
#                - Strict anti-hallucination citation + verbatim-quote gate
#                - Hardcoded 38 CFR § 14.629 educational disclaimer
#                - Seamless deterministic offline fallback when no internet/key
# ==============================================================================
"""Citation-Locked Gemini API Coach with Deterministic Offline Fallback."""

from __future__ import annotations

from dataclasses import dataclass, field
import json
from typing import Callable, List, Optional, Tuple
import urllib.error
import urllib.request

from vrt.pii_scrubber import scrub_pii
from vrt.rag_engine import SearchHit, verify_citations

HARDCODED_DISCLAIMER = (
    "Educational self-help only (38 CFR § 14.629). VRT is NOT a VA-accredited "
    "representative, lawyer, or doctor, and does not file claims. Free accredited VSO "
    "help: https://www.va.gov/ogc/apps/accreditation/index.asp"
)

DEFAULT_GEMINI_MODEL = "gemini-3.8-flash"

SYSTEM_PROMPT = (
    "You are an educational VA disability exam preparation helper.\n"
    "RULES:\n"
    "1. Use plain 6th-grade English and short sentences.\n"
    "2. NEVER advise anyone to exaggerate, lie, or invent symptoms.\n"
    "3. Help the veteran honestly describe their worst days, flare-ups, and daily limits.\n"
    "4. ONLY cite chunk_ids and verbatim quotes from the [VERIFIED SOURCES] below.\n"
    "5. Return valid JSON with keys: plain_english_summary, what_examiner_checks, "
    "how_to_describe_truthfully, common_pitfalls, cited_chunk_ids, paired_quotes."
)


@dataclass(frozen=True)
class CoachResponse:
    """Structured coaching output with mandatory verified citations."""

    plain_english_summary: str
    what_examiner_checks: List[str]
    how_to_describe_truthfully: List[str]
    common_pitfalls: List[str]
    cited_chunk_ids: List[str]
    paired_quotes: List[Tuple[str, str]] = field(default_factory=list)
    used_cloud_ai: bool = False
    disclaimer: str = HARDCODED_DISCLAIMER


def build_deterministic_offline_response(
    hits: List[SearchHit],
    *,
    notice: str = "",
) -> CoachResponse:
    """Builds a safe, deterministic response directly from retrieved VA rules.

    Args:
        hits: Retrieved SearchHit chunks from vrt_knowledge.db.
        notice: Optional plain-English status message (e.g., offline notice).

    Returns:
        CoachResponse grounded 100% in local verified chunks.
    """
    if not hits:
        return CoachResponse(
            plain_english_summary=notice or "No matching VA rules were found for that question.",
            what_examiner_checks=["Bring your appointment letter and describe your daily symptoms honestly."],
            how_to_describe_truthfully=["Explain your worst days, flare-ups, and what daily tasks are harder."],
            common_pitfalls=["Saying 'I am fine' out of habit when the examiner greets you."],
            cited_chunk_ids=[],
            paired_quotes=[],
            used_cloud_ai=False,
            disclaimer=HARDCODED_DISCLAIMER,
        )

    return CoachResponse(
        plain_english_summary=notice or "Showing official VA rules and checklists from your local library:",
        what_examiner_checks=[f"{h.cfr_ref} — {h.title}" for h in hits],
        how_to_describe_truthfully=[
            "Describe how often your symptoms happen, how severe they get, and how long flare-ups last.",
            "Tell the examiner when pain or weakness limits walking, standing, lifting, sleeping, or working.",
        ],
        common_pitfalls=[
            "Only describing a good day instead of your worst flare-up days.",
            "Pushing through painful motion without telling the examiner where pain starts (38 CFR § 4.59).",
        ],
        cited_chunk_ids=[h.chunk_id for h in hits],
        paired_quotes=[(h.chunk_id, h.content[:60]) for h in hits if len(h.content) >= 20],
        used_cloud_ai=False,
        disclaimer=HARDCODED_DISCLAIMER,
    )


def _default_gemini_transport(api_key: str, model: str, prompt: str, timeout: int = 20) -> dict:
    """Calls Gemini REST generateContent endpoint using certifi SSL."""
    import certifi
    import ssl

    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
    body = {
        "systemInstruction": {"parts": [{"text": SYSTEM_PROMPT}]},
        "contents": [{"role": "user", "parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.2, "responseMimeType": "application/json"},
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json", "User-Agent": "VA_Rating_Tool/1.0"},
        method="POST",
    )
    ctx = ssl.create_default_context(cafile=certifi.where())
    with urllib.request.urlopen(req, context=ctx, timeout=timeout) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    text = payload["candidates"][0]["content"]["parts"][0]["text"]
    return json.loads(text)


def ask_gemini_coach(
    question: str,
    hits: List[SearchHit],
    *,
    known_names: List[str],
    api_key: Optional[str] = None,
    model: str = DEFAULT_GEMINI_MODEL,
    transport: Optional[Callable[[str, str, str], dict]] = None,
) -> CoachResponse:
    """Answers a veteran's question using PII-scrubbed, citation-locked Gemini or offline fallback.

    Args:
        question: Veteran's plain-English question.
        hits: Retrieved SearchHit chunks from rag_engine.search_corpus().
        known_names: Required list of vault names for fail-closed PII scrubbing.
        api_key: Optional Gemini API key (None -> deterministic offline mode).
        model: Gemini model ID (default: gemini-3.8-flash).
        transport: Optional callable(api_key, model, prompt) -> dict for testing.

    Returns:
        Verified CoachResponse with hardcoded 38 CFR § 14.629 disclaimer.
    """
    if not hits:
        return build_deterministic_offline_response([], notice="No matching VA rules found for that question.")

    if not api_key:
        return build_deterministic_offline_response(
            hits,
            notice="Offline / No API key active — showing official VA rules directly (no internet needed).",
        )

    # Mandatory fail-closed PII scrub before any outbound cloud call
    scrubbed_q, _ = scrub_pii(question, known_names=known_names)
    sources_block = "\n".join(
        f"[{h.chunk_id}] ({h.cfr_ref} - {h.title}): {h.content[:1200]}"
        for h in hits
    )
    prompt = f"VETERAN QUESTION:\n{scrubbed_q}\n\n[VERIFIED SOURCES]:\n{sources_block}"
    caller = transport or _default_gemini_transport

    # Try up to 2 attempts; fall back cleanly to deterministic response if unverified or offline
    for _ in (1, 2):
        try:
            raw = caller(api_key, model, prompt)
            cited_ids = list(raw.get("cited_chunk_ids") or [])
            raw_pairs = raw.get("paired_quotes") or []
            paired: List[Tuple[str, str]] = [
                (str(p[0]), str(p[1])) for p in raw_pairs if isinstance(p, (list, tuple)) and len(p) == 2
            ]
            if verify_citations(cited_ids, paired, hits):
                return CoachResponse(
                    plain_english_summary=str(raw.get("plain_english_summary", "")),
                    what_examiner_checks=[str(x) for x in (raw.get("what_examiner_checks") or [])],
                    how_to_describe_truthfully=[str(x) for x in (raw.get("how_to_describe_truthfully") or [])],
                    common_pitfalls=[str(x) for x in (raw.get("common_pitfalls") or [])],
                    cited_chunk_ids=cited_ids,
                    paired_quotes=paired,
                    used_cloud_ai=True,
                    disclaimer=HARDCODED_DISCLAIMER,
                )
        except Exception:
            break

    return build_deterministic_offline_response(
        hits,
        notice="Cloud AI is unavailable or returned an unverified answer — showing official VA rules directly.",
    )
