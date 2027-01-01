# VA Rating Tool (`VRT`)

> **Status:** **v1.0.0 Built & Running Locally** (M0–M5 complete; **84/84 unit & integration tests passing**, 0 skipped).  
> **License:** **GNU General Public License v3.0 or later (`GPL-3.0-or-later`)** — see [LICENSE](LICENSE). Copyleft guarantees VRT and any redistributed modifications stay open source so nobody can lock it up as proprietary software.  
> **Connectivity & Portability:** **Decentralized & Portable** (runs on each veteran's or service member's own Windows, macOS, or Linux computer, or on a USB drive via `PORTABLE_MODE.txt` — no central server). **Internet IS REQUIRED for Gemini AI coaching** (Gemini runs on Google's cloud servers, not locally; Google API keys do not work offline) and for optional live **2026+ RAG updates**. Without internet, **AI chat is disabled** and all local tools (VA Math, C&P Exam Walkthrough, local 2026 VA Knowledge Library, Encrypted Symptom Vault, Printable C&P Packet Builder, and Human/OS/Offline Voice Guides) work **100% offline**.  
> **Storage & Minimum Specs:** **~145–190 MB** minimal core (**~570–730 MB** with full offline speech models); requires **1.5 GB free disk** minimum (**3–5 GB** recommended), **4 GB RAM** minimum (**8 GB+** recommended), Windows 10 (1809+) / macOS 12+ / Linux 64-bit. See [03_SRD_System_Requirements.md](docs/03_SRD_System_Requirements.md) and [16_INTERNET_STORAGE_AND_MINIMUMS.md](docs/16_INTERNET_STORAGE_AND_MINIMUMS.md).  
> **Target Users:** Any U.S. veteran or service member, in **any era and any branch** (Vietnam, Gulf War, Post-9/11, PACT Act, BDD, National Guard, Reserve, MST). Designed so an 80-year-old who can **read, type, speak, or listen** can use it alone.  
> **Compliance Posture:** Educational & Self-Help C&P Exam Prep / Symptom-Journal Tool (**38 CFR § 14.629** compliant — **not** an unaccredited claims representative or legal advice).

---

## 1-Click Launch (Recommended for Veterans & Caregivers)

Double-click the launcher for your computer — it creates `.venv` if needed, installs dependencies, starts `http://127.0.0.1:8765/`, and opens your browser automatically:

- **macOS:** Double-click [`Start_VA_Rating_Tool.command`](Start_VA_Rating_Tool.command)
- **Windows:** Double-click [`Start_VA_Rating_Tool.bat`](Start_VA_Rating_Tool.bat)
- **Linux:** Run [`./start_va_rating_tool.sh`](start_va_rating_tool.sh)

### Manual Terminal Launch (Developers)

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m vrt.launcher   # or .venv/bin/python -m vrt.app
```

---

## Key Features Included

1. **VA Math & Bilateral Calculator (`vrt/va_math.py`, `vrt/engine.py`)** — Deterministic `38 CFR § 4.25` combined ratings, `§ 4.26(d)` bilateral factor + 2023 exclusion rule, `§ 4.16` TDIU checks, SMC-K/S/L, and `§ 3.309(e)` / PACT Act presumptives.
2. **2026-Current RAG Knowledge Library & Perpetual Auto-Chunking Updater (`vrt/rag.py`, `vrt/updater.py`)** — Pre-indexed SQLite FTS5 corpus (`resources/vrt_knowledge.db`) covering 38 CFR Part 4, M21-1, DBQs, PACT Act, and Feb 2026 VA medication/procedure rules. Refresh anytime with `.venv/bin/python -m vrt.updater` (SHA-256 deduplicated, zero duplicate chunks).
3. **C&P Exam Walkthrough & Printable C&P Packet (`vrt/walkthrough.py`, `vrt/packet_builder.py`)** — Condition-specific C&P practice cards, flare-up/DeLuca gap feedback, large-print Cheat Sheet, Symptom Diary, Doctor DBQ Checklist, and VA Form 21-4138 Lay Statement exporter.
4. **Human-Recorded Walkthrough Voices & Single `Hear` Control (`vrt/custom_voice_packs.py`, `vrt/voice.py`, `vrt/app.py`)** — Stays quiet until `Hear` is tapped (no overlapping voices). Ethan, caregivers, or VSO volunteers can record or drop in real human `.wav`/`.mp3`/`.m4a`/`.ogg` clips instead of computer voices.
5. **Citation-Grounded Gemini Helper + Easy Key Switcher (`vrt/coach.py`, `vrt/key_manager.py`, `vrt/privacy.py`)** — Enforces verbatim `chunk_id` + CFR/DC verification, strips PII on Free Tier keys, encrypts `keys.enc` locally, and falls back deterministically to saved VA rules when offline.
6. **Encrypted Local Vault & USB Portable Mode (`vrt/vault.py`)** — AES/PBKDF2-encrypted `veteran_vault.db` with one-click USB backup (`PORTABLE_MODE.txt`).

---

## Folder Structure

```text
VA_Rating_Tool/
├── README.md                                  # Master overview, 1-click quickstart & index
├── LICENSE                                    # GNU GPL v3.0
├── pyproject.toml / requirements.txt          # Package metadata & pinned OSS dependencies
├── Start_VA_Rating_Tool.{command,bat}         # 1-click macOS & Windows launchers
├── start_va_rating_tool.sh                    # 1-click Linux launcher
├── vrt/                                       # Production Python package (app, rag, updater, voice, vault, etc.)
├── resources/                                 # Official 38 CFR / PACT Act / 2026 updates & vrt_knowledge.db
├── tests/                                     # 84+ non-skipped unit & integration tests
├── docs/                                      # PRDs, FRD, SRD, ScopeLock, UX, Domain & 2026 updates
├── pseudocode/                                # Complete start-to-finish pseudocode (00..11)
└── _archive_drafts/                           # Preserved earlier exploratory drafts (historical)
```
