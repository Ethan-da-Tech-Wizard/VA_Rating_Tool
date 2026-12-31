# VA_Rating_Tool (`VRT`) — Master Documentation & Pseudocode Workspace

**Target GitHub Repo:** `github.com/Ethan-da-Tech-Wizard/VA_Rating_Tool`  
**Phase:** Documentation & Start-to-Finish Pseudocode (Pre-Implementation)  
**License:** GPL-3.0-or-later  

Read [docs/00_START_HERE.md](docs/00_START_HERE.md) first. Then the plain-language facts, the simple-path decision, and the plain pseudocode. The notes below are the engineering draft. There is no app yet.

---

## Folder Structure

- [`docs/`](docs/) — Complete Engineering, Regulatory, UX, and Risk Documentation:
  1. [01_PRD_Product_Requirements.md](docs/01_PRD_Product_Requirements.md) — Problem, personas (non-tech-savvy Vietnam vet), value props, metrics
  2. [02_FRD_Functional_Requirements.md](docs/02_FRD_Functional_Requirements.md) — Walkthroughs, VA math, hybrid RAG, Gemini/Ollama, privacy vault
  3. [03_SRD_System_Requirements_and_Architecture.md](docs/03_SRD_System_Requirements_and_Architecture.md) — System architecture, `sqlite-vec` + FTS5 RAG, Gemini/Ollama orchestrator
  4. [04_SCOPELOCK_AND_MILESTONES.md](docs/04_SCOPELOCK_AND_MILESTONES.md) — Strict in-scope/out-of-scope boundaries and M0–M5 gates
  5. [05_RISK_REGISTER.md](docs/05_RISK_REGISTER.md) — Legal/UPL, privacy, hallucination, rate-limit, and accessibility risks
  6. [06_VA_REGULATORY_AND_LITERATURE_CORPUS.md](docs/06_VA_REGULATORY_AND_LITERATURE_CORPUS.md) — eCFR, M21-1, DBQs, PACT Act, BVA/CAVC, § 4.25 & § 4.26(d) math
  7. [07_OPEN_SOURCE_STACK_AND_TOOLS.md](docs/07_OPEN_SOURCE_STACK_AND_TOOLS.md) — Reusable open-source libraries & licenses
  8. [08_UX_ACCESSIBILITY_SPEC.md](docs/08_UX_ACCESSIBILITY_SPEC.md) — WCAG 2.2 AAA, 18px+ text, 6th-grade English, printable C&P packet
  9. [09_SECURITY_PRIVACY_AND_COMPLIANCE.md](docs/09_SECURITY_PRIVACY_AND_COMPLIANCE.md) — 38 CFR § 14.629 UPL guardrails & 18-ID HIPAA PII redaction
- [`pseudocode/`](pseudocode/) — Start-to-Finish Pseudocode Blueprint (Rule 25):
  1. [01_app_and_gui_lifecycle.pseudo.md](pseudocode/01_app_and_gui_lifecycle.pseudo.md)
  2. [02_va_corpus_ingestion_and_rag.pseudo.md](pseudocode/02_va_corpus_ingestion_and_rag.pseudo.md)
  3. [03_deterministic_38cfr_rating_engine.pseudo.md](pseudocode/03_deterministic_38cfr_rating_engine.pseudo.md)
  4. [04_cp_exam_walkthrough_and_llm_agent.pseudo.md](pseudocode/04_cp_exam_walkthrough_and_llm_agent.pseudo.md)
  5. [05_privacy_redaction_and_local_store.pseudo.md](pseudocode/05_privacy_redaction_and_local_store.pseudo.md)
- [`research/`](research/) — Verified primary sources, URLs, and stack comparisons.
