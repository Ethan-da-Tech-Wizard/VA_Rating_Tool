# Pseudocode 03 — Citation-Locked Gemini Coach (Online Only) & Deterministic Offline Fallback

```text
MODULE vrt.llm

HARDCODED_DISCLAIMER = (
    "Educational self-help only (38 CFR § 14.629). VRT is NOT a VA-accredited "
    "representative, lawyer, or doctor, and does not file claims. Free accredited VSO "
    "help: https://www.va.gov/ogc/apps/accreditation/index.asp"
)

// ============================================================================
// FAIL-CLOSED 18-IDENTIFIER HIPAA / VA PII SCRUBBER
// ============================================================================
FUNCTION scrub_pii(raw_text: str, vault_conn: SQLiteConn) -> Tuple[str, int]:
    // Fail closed if vault cannot be read to load veteran/family/doctor names
    IF vault_conn IS None:
        raise PrivacyError("Local vault unavailable; refusing to send text to cloud API.")
    known_names = vault_conn.load_all_redaction_names()   // veteran, spouse, doctors
    text = raw_text
    count = 0

    FOR name IN sorted(known_names, key=len, reverse=True):
        IF len(name.strip()) >= 2 AND regex_search_ci(word_boundary(name), text):
            text = regex_sub_ci(word_boundary(name), "[NAME_REDACTED]", text)
            count += 1

    // Scrub SSN (dashes/spaces/last-4), VA C-File (7-digit & C-/XC-/CSS), 10-digit DoD EDIPI,
    // MRNs, phones, emails, street addresses, ZIPs, URLs, IPs, and all non-year dates
    FOR label, pattern IN HIPAA_18_PATTERNS:
        text, n = apply_pattern_redaction(text, label, pattern)
        count += n

    // Final residual safety check: abort if SSN/EDIPI-like pattern still survives
    IF has_residual_high_risk_id(text):
        raise PrivacyError("Potential ID remained after redaction; cloud call blocked.")
    RETURN (text, count)

// ============================================================================
// CITATION-LOCKED GEMINI COACH (REQUIRES INTERNET + API KEY)
// ============================================================================
FUNCTION ask_gemini_coach(question: str, chunks: List[CorpusChunk], vault_conn: SQLiteConn,
                          dc_criteria: Optional[str] = None) -> CoachResponse:
    IF empty(chunks):
        RETURN build_deterministic_offline_response([], notice="No matching VA rules found for that query.")

    IF NOT network_available() OR NOT api_key_configured():
        RETURN build_deterministic_offline_response(chunks, notice="No internet or API key; showing official VA rules directly.")

    scrubbed_q, _ = scrub_pii(question, vault_conn)
    // Call google-genai with user's active key & configured model (e.g. gemini-3.8-flash)
    FOR attempt IN [1, 2]:
        TRY:
            resp = gemini_client.generate_structured(
                model=vault_conn.get_active_model_id(),   // default: "gemini-3.8-flash"
                prompt=build_grounded_prompt(scrubbed_q, chunks, dc_criteria),
                schema=CoachResponseSchema,
                timeout=20
            )
            IF verify_grounded_response(resp, chunks):
                resp.disclaimer = HARDCODED_DISCLAIMER   // Always injected deterministically
                RETURN resp
        CATCH (AuthError, Quota429Error, NetworkError, CaptivePortalError):
            BREAK

    // Retry failed or network/quota error -> deterministic offline response (never crash)
    RETURN build_deterministic_offline_response(chunks, notice="Cloud AI unavailable; showing verified VA rules directly.")

FUNCTION verify_grounded_response(resp: CoachResponse, chunks: List[CorpusChunk]) -> bool:
    // Reject empty-list bypass! Must cite >= 1 valid chunk and >= 1 paired quote >= 20 chars
    IF empty(resp.cited_chunk_ids) OR empty(resp.paired_quotes):
        RETURN False
    chunk_map = {c.chunk_id: normalize(c.content) for c in chunks}
    FOR cid IN resp.cited_chunk_ids:
        IF cid NOT IN chunk_map:
            RETURN False
    FOR pair IN resp.paired_quotes:
        IF pair.chunk_id NOT IN chunk_map OR len(pair.quote) < 20:
            RETURN False
        IF normalize(pair.quote) NOT IN chunk_map[pair.chunk_id]:
            RETURN False
    // Verify no invented CFR/DC/percentage appears in prose outside retrieved chunks + input
    IF contains_unverified_cfr_or_dc(resp.all_prose_text(), chunk_map.values()):
        RETURN False
    RETURN True

FUNCTION build_deterministic_offline_response(chunks: List[CorpusChunk], notice: str = "") -> CoachResponse:
    RETURN CoachResponse(
        plain_english_summary=notice or "Official VA rules and checklists for your topic:",
        what_examiner_checks=[f"{c.cfr_ref}: {c.title}" for c in chunks],
        how_to_describe_truthfully=["Describe your worst days, flare-ups, and daily limits honestly."],
        common_pitfalls=["Saying 'I am fine' out of habit when asked how you are doing."],
        cited_chunk_ids=[c.chunk_id for c in chunks],
        paired_quotes=[],
        disclaimer=HARDCODED_DISCLAIMER
    )
```
