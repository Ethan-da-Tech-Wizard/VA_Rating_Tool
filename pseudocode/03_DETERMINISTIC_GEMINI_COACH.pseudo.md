# Pseudocode 03: Citation-Locked Gemini Coach & PII Scrubber

```text
PROGRAM: VRT_Deterministic_Gemini_Coach
PURPOSE: Provide plain-English C&P exam coaching via Google Gemini API (`google-genai`)
         with strict PII scrubbing, structured JSON output, and deterministic citation
         verification against local SQLite chunks.

SCHEMA CoachResponse (Pydantic):
    plain_english_summary: str
    what_examiner_checks: List[str]
    how_to_describe_truthfully: List[str]
    common_pitfalls: List[str]
    cited_chunk_ids: List[str]
    verbatim_quotes: List[str]
    disclaimer: str

FUNCTION scrub_pii(text: str) -> Tuple[str, List[str]]:
    # Fail-closed regex scrubber before any external API call
    1. Replace SSN patterns (`\b\d{3}-\d{2}-\d{4}\b`) -> "[REDACTED_SSN]"
    2. Replace VA File Numbers / 8-9 digit IDs -> "[REDACTED_ID]"
    3. Replace emails, phone numbers, street addresses, DOBs -> "[REDACTED]"
    4. Strip user-configured veteran full name if stored in VAULT_DB.
    5. RETURN (scrubbed_text, list_of_redaction_types)
END FUNCTION

FUNCTION ask_gemini_coach(db_conn, condition_query: str, anonymized_symptoms: str, api_key: Optional[str]) -> CoachResponse:
    1. Retrieve grounded regulatory chunks locally:
       chunks = hybrid_search(db_conn, condition_query, top_k=6)
       valid_ids = {c.chunk_id: c for c in chunks}
    2. IF api_key is None OR offline_mode_enabled:
       RETURN build_deterministic_offline_response(chunks)
    3. Scrub all text inputs:
       clean_query, _    = scrub_pii(condition_query)
       clean_symptoms, _ = scrub_pii(anonymized_symptoms)
    4. Build system instruction:
       - "You are an educational VA C&P exam prep coach. Follow 38 CFR § 14.629: never give legal advice, never predict claim outcomes, never tell the veteran to exaggerate."
       - "Write at an 8th-grade reading level for a senior veteran."
       - "Cite ONLY chunk_ids from the provided [SOURCES] block."
    5. Call google-genai client.models.generate_content(
           model="gemini-flash-latest",
           contents=format_prompt(clean_query, clean_symptoms, chunks),
           config=GenerateContentConfig(
               response_mime_type="application/json",
               response_schema=CoachResponse,
               temperature=0.1
           )
       )
    6. Deterministic Citation Verification Gate:
       - Parse JSON into CoachResponse.
       - VERIFY every id IN response.cited_chunk_ids exists IN valid_ids.
       - VERIFY every quote IN response.verbatim_quotes appears (normalized whitespace) inside the cited chunk content.
       - IF verification fails:
           - Retry once with explicit error feedback, OR
           - Fall back to `build_deterministic_offline_response(chunks)` and flag "Verified Offline View".
    7. RETURN verified CoachResponse.
END FUNCTION
```
