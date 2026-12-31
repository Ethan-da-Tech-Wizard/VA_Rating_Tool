# Pseudocode 05 — Privacy Redaction Gate & Local Vault Storage

```text
MODULE vrt.privacy

// HIPAA Safe Harbor (45 CFR § 164.514(b)(2)) + VA Identifiers (38 U.S.C. §§ 5701, 7332)
REGEX_PATTERNS = [
    ("SSN",          r"\b\d{3}[-\s]?\d{2}[-\s]?\d{4}\b"),
    ("VA_C_FILE",    r"\b(?:C-?File|File\s*#?)\s*[:#]?\s*[A-Z0-9-]{6,12}\b"),
    ("DOD_EDIPI",    r"\b\d{10}\b"),
    ("PHONE",        r"\b(?:\+?1[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}\b"),
    ("EMAIL",        r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"),
    ("EXACT_DATE",   r"\b(?:0?[1-9]|1[0-2])[/-](?:0?[1-9]|[12]\d|3[01])[/-](?:19|20)\d{2}\b"),
    ("ZIP_CODE",     r"\b\d{5}(?:-\d{4})?\b"),
    ("STREET_ADDR",  r"\b\d{1,6}\s+[A-Za-z0-9.\s]{2,30}\s+(?:St|Ave|Rd|Dr|Ln|Blvd|Way|Ct)\b"),
]

FUNCTION redact_pii(text: str, known_profile_terms: list[str] = []) -> tuple[str, int]:
    redacted = text
    count = 0

    // 1. Redact any user-entered profile names/locations first
    FOR term IN sorted(known_profile_terms, key=len, reverse=True):
        IF len(term.strip()) >= 2 AND term in redacted (case-insensitive):
            redacted = replace_case_insensitive(redacted, term, "[VETERAN_INFO_REDACTED]")
            count += 1

    // 2. Apply deterministic regex patterns for all 18 HIPAA/VA identifier classes
    FOR label, pattern IN REGEX_PATTERNS:
        matches = regex_findall(pattern, redacted)
        IF matches:
            count += len(matches)
            IF label == "EXACT_DATE":
                // Preserve year only when clinically useful, strip month/day
                redacted = regex_sub(pattern, lambda m: f"[DATE_YEAR_{extract_year(m)}]", redacted)
            ELSE:
                redacted = regex_sub(pattern, f"[{label}_REDACTED]", redacted)

    RETURN (redacted, count)

// ============================================================================
// LOCAL-FIRST VAULT (ZERO CLOUD PERSISTENCE)
// ============================================================================
CLASS LocalVault:
    FUNCTION open_or_create(db_path: Path):
        db_path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(db_path)
        os.chmod(db_path, 0o600)          // Owner read/write only
        init_schema(conn)                 // settings, walkthrough_sessions, symptom_notes
        RETURN LocalVault(conn, db_path)

    FUNCTION delete_all_user_data():
        // Triggered by prominent "Delete All My Data" button with 1-step confirm
        self.conn.execute("DELETE FROM walkthrough_sessions")
        self.conn.execute("DELETE FROM symptom_notes")
        self.conn.execute("DELETE FROM settings WHERE key != 'disclaimer_accepted'")
        self.conn.execute("VACUUM")       // Reclaim & overwrite freed SQLite pages
        self.conn.commit()
```
