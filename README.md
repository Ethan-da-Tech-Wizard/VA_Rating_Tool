# VA Rating Tool (`VRT`) — Finalized Documentation & Pseudocode

> **Phase:** The percent check runs on this computer. The helper, the document library, and the installer are not built.  

## Open the percent check

From this folder:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m vrt.app
```

Then open `http://127.0.0.1:8765/` on this computer. The page does not save what you type. The helper is not on that page. Gemini is not on this computer.

> **License:** **GNU General Public License v3.0 or later (`GPL-3.0-or-later`)** — see [LICENSE](LICENSE). Copyleft guarantees VRT and any redistributed modifications stay open source so nobody can lock it up as proprietary software.  
> **Connectivity & Portability:** **Decentralized & Portable** (runs on each veteran's own Windows, macOS, or Linux computer, or a USB drive—no central server). **Internet IS REQUIRED for Gemini AI coaching** (Gemini runs on Google's cloud servers, not locally; Google API keys do not work offline). Without internet, **AI chat is disabled** and only the deterministic non-AI tools (VA Math, SMC/TDIU/Presumptive screeners, local document search/viewer, offline voice STT/TTS, and printing) work.  
> **Storage & Minimum Specs:** **~570–730 MB** full offline bundle (**~145–190 MB** minimal core without local voice/embeddings); requires **1.5 GB free disk** minimum (**3–5 GB** recommended), **4 GB RAM** minimum (**8 GB+** recommended), Windows 10 (1809+) / macOS 12+ (13.3+ for `onnxruntime` wheels) / Linux 64-bit. See [03_SRD_System_Requirements.md](docs/03_SRD_System_Requirements.md) for full details.  
> **Target Users:** Any U.S. veteran or person still serving, in any era and any branch, including the National Guard and the Reserve. An 80-year-old who can **read, type, speak, or listen** must be able to use it alone. Vietnam service is not required.  
> **Compliance Posture:** Educational & Self-Help C&P Exam Prep / Symptom-Journal Tool (**38 CFR § 14.629** compliant — **not** an unaccredited claims representative or legal advice).

---

## Folder Structure

```text
VA_Rating_Tool/
├── README.md                                  # Master overview & navigation index
├── LICENSE                                    # GNU GPL v3.0
├── docs/                                      # Finalized requirements, domain, UX, & OSS specs
│   ├── 01_PRD_Product_Requirements.md         # Vision, veteran personas, user journeys, non-goals
│   ├── 02_FRD_Functional_Requirements.md      # Functional modules, AI+Doc viewer, VA Math/SMC, Multi-Key
│   ├── 03_SRD_System_Requirements.md          # Loopback 127.0.0.1 architecture, security, hardware, OSS
│   ├── 04_SCOPELOCK_AND_MILESTONES.md         # Locked v1.0.0 Scope & M0-M5 acceptance gates
│   ├── 05_RISK_REGISTER.md                    # 38 CFR § 14.629, PHI/PII, hallucination, UX, & API risks
│   ├── 06_DATA_AND_RAG_ARCHITECTURE.md        # eCFR/DBQ/M21-1/BVA ingestion & SQLite FTS5 + sqlite-vec
│   ├── 07_UX_ACCESSIBILITY_SPEC.md            # 18pt+ WCAG AAA, zero-typing voice loop, side-by-side doc view
│   ├── 08_VA_DOMAIN_LITERATURE_AND_RESOURCES.md # 38 CFR Pt 4, PACT Act (38 USC 1116), SMC-K/S/L, M21-1
│   ├── 09_OSS_TOOLING_AND_LICENSE_AUDIT.md    # GPL-3.0-or-later & verified compatible OSS stack
│   ├── 10_PLAIN_ANSWERS_AND_SPOKEN_GUIDES.md  # Plain-English answers & 13 full spoken guide scripts
│   └── 16_INTERNET_STORAGE_AND_MINIMUMS.md    # Verified internet boundary, byte counts & minimums
├── pseudocode/                                # Complete start-to-finish pseudocode (00..11)
│   ├── 00_SYSTEM_ARCHITECTURE_FLOW.pseudo.md  # Startup, loopback server, offline/hybrid routing
│   ├── 01_CORPUS_INGESTION_AND_RAG.pseudo.md  # eCFR XML/JSON + PACT Act + DBQ ingestion & RRF search
│   ├── 02_VA_MATH_AND_COMBINED_RATING.pseudo.md # § 4.25, § 4.26(d) bilateral opt, TDIU, SMC-K/S/L, § 3.309(e)
│   ├── 03_DETERMINISTIC_GEMINI_COACH.pseudo.md # PII scrubber, Free/Paid gate, Structured JSON verifier
│   ├── 04_CP_EXAM_WALKTHROUGH_ENGINE.pseudo.md # Guided C&P exam prep & flare-up/DeLuca gap feedback
│   ├── 05_PACKET_AND_LAY_STATEMENT_BUILDER.pseudo.md # 1-page large-print Cheat Sheet & 21-4138 draft
│   ├── 06_LOCAL_VAULT_AND_PRIVACY.pseudo.md   # AES-256-GCM local-only vault & USB/caregiver backup
│   ├── 07_ACCESSIBLE_GUI_WIZARD.pseudo.md     # 1-button-per-step UI + Talk-to-AI & Show-Document split view
│   ├── 08_VOICE_STT_TTS_AND_DOC_VIEWER.pseudo.md # Offline STT, piper-tts (CC0/PD voice), pypdfium2 viewer
│   ├── 09_API_KEY_MANAGER_AND_ONBOARDING.pseudo.md # Local multi-key switcher & audible screen guides
│   ├── 10_SPOKEN_GUIDES_AND_FREEZE.pseudo.md  # Spoken guide parser & pre-build feature freeze check
│   └── 11_HTTP_API_CONTRACTS.pseudo.md        # Complete FastAPI routes, Pydantic schemas & error codes
├── resources/
│   └── official_sources.json                  # Verified ecfr.gov, benefits.va.gov, KnowVA, BVA, VA API URLs
└── _archive_drafts/                           # Preserved earlier exploratory drafts (historical)
```
