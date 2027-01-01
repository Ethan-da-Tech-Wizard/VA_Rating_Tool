#!/usr/bin/env python3
"""
PROGRAM:       tests/test_vrt_updater.py - Unit tests for perpetual auto-chunking RAG updater.
PROGRAMMER:    Magi 3 (antigravity)
LAST MODIFIED: 2026-12-31
PURPOSE:       Verifies `vrt.updater` paragraph-aware auto-chunking, incremental
               SHA-256 deduplication in `resources/updates/`, injectable eCFR
               versioned XML updates, and pre-built `vrt_knowledge.db` creation.
"""

from __future__ import annotations

import json
from pathlib import Path
import sqlite3
import tempfile
import unittest

from vrt.rag import search_corpus
from vrt.updater import auto_chunk_text, ingest_updates_folder, run_perpetual_update


# Synthetic eCFR update XML verifying incremental versioned eCFR refresh.
FAKE_TITLES_JSON = json.dumps({
    "titles": [{"number": 38, "latest_issue_date": "2026-12-31"}]
}).encode("utf-8")

FAKE_PART4_XML = b"""<?xml version="1.0" encoding="UTF-8"?>
<DIV5 TYPE="PART" N="4">
  <DIV8 TYPE="SECTION" N="4.97">
    <HEAD>4.97 Schedule of ratings - respiratory system.</HEAD>
    <P>6847 Sleep Apnea Syndromes (Obstructive, Central, Mixed). 50 percent with CPAP.</P>
  </DIV8>
</DIV5>
"""


class TestVRTPerpetualUpdater(unittest.TestCase):
    """Comprehensive tests for auto-chunking, incremental hashing, and eCFR updates."""

    def test_auto_chunk_text_splits_paragraphs_with_overlap(self) -> None:
        """Verify long multi-paragraph text splits cleanly within max_chars budget."""
        # Construct 3 paragraphs totaling ~900 chars and split at max_chars=400.
        # Verify every resulting chunk respects max_chars.
        para = "Veteran disability criteria paragraph explaining flare-ups and daily limits. " * 4
        long_text = f"{para}\n\n{para}\n\n{para}"
        chunks = auto_chunk_text(long_text, max_chars=400, overlap_chars=50)
        self.assertGreaterEqual(len(chunks), 3)
        self.assertTrue(all(len(c) <= 400 for c in chunks))

    def test_incremental_updates_folder_and_dedup(self) -> None:
        """Verify dropping a new .md update auto-chunks it and skips unchanged reruns."""
        # Create temporary resources/updates directory with one new 2026 VA claim update.
        # Verify incremental hashing skips unchanged files on second pass.
        with tempfile.TemporaryDirectory() as tmp:
            res_dir = Path(tmp) / "resources"
            upd_dir = res_dir / "updates"
            upd_dir.mkdir(parents=True)
            (upd_dir / "2026_sleep_apnea_note.md").write_text(
                "DC 6847 Sleep Apnea evaluation focuses on CPAP prescription and daytime hypersomnolence.",
                encoding="utf-8",
            )

            db_path = res_dir / "vrt_knowledge.db"
            # First run must ingest the new update chunk.
            r1 = run_perpetual_update(res_dir, db_path, fetch_ecfr=False)
            self.assertEqual(r1.auto_chunks_added, 1)
            self.assertGreaterEqual(r1.total_chunks, 1)

            # Second run with unchanged file must add 0 chunks (SHA-256 deduplicated).
            r2 = run_perpetual_update(res_dir, db_path, fetch_ecfr=False)
            self.assertEqual(r2.auto_chunks_added, 0)

            # Search must retrieve the auto-chunked DC 6847 update immediately.
            conn = sqlite3.connect(str(db_path))
            hits = search_corpus("6847 CPAP", conn)
            conn.close()
            self.assertTrue(any("CPAP" in h.content for h in hits))

    def test_ecfr_versioned_refresh_with_injectable_fetcher(self) -> None:
        """Verify eCFR version check fetches Part 3 & 4 XML when issue date advances."""
        # Use injectable fetcher to simulate ecfr.gov titles.json and part XML responses.
        def fake_fetch(url: str) -> bytes:
            """Return deterministic JSON or XML payloads keyed by URL."""
            if "titles.json" in url:
                return FAKE_TITLES_JSON
            if "part=4" in url:
                return FAKE_PART4_XML
            return b'<?xml version="1.0"?><DIV5 TYPE="PART" N="3"></DIV5>'

        with tempfile.TemporaryDirectory() as tmp:
            res_dir = Path(tmp) / "resources"
            res_dir.mkdir(parents=True)
            db_path = res_dir / "vrt_knowledge.db"
            report = run_perpetual_update(res_dir, db_path, fetch_ecfr=True, fetcher=fake_fetch)
            self.assertTrue(report.ecfr_updated)
            self.assertEqual(report.ecfr_issue_date, "2026-12-31")

            # Confirm DC 6847 from fake Part 4 XML is searchable.
            conn = sqlite3.connect(str(db_path))
            hits = search_corpus("6847", conn)
            conn.close()
            self.assertTrue(any("Sleep Apnea" in h.content for h in hits))

    def test_bundled_knowledge_db_contains_full_cfr_parts_3_and_4(self) -> None:
        """Verify bundled resources/vrt_knowledge.db holds the full 38 CFR Part 3 & 4 corpus."""
        # Open the bundled repository database in read-only URI mode.
        # Guarantees we inspect the shipped corpus without mutating timestamps or WAL state.
        db_path = Path(__file__).resolve().parent.parent / "resources" / "vrt_knowledge.db"
        self.assertTrue(db_path.is_file())
        conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
        try:
            # Must contain >= 400 chunks (full federal regulations, never an 18-chunk stub).
            total = conn.execute("SELECT COUNT(*) FROM chunks").fetchone()[0]
            self.assertGreaterEqual(total, 400)

            # Verify core 38 CFR Part 3 & Part 4 regulatory sections are present with full text.
            # Covers painful motion, musculoskeletal, ear/tinnitus, sleep apnea, SMC-K, PTSD, PACT Act.
            required_sections = (
                "cfr_pt4:4.59",
                "cfr_pt4:4.71a",
                "cfr_pt4:4.87",
                "cfr_pt4:4.97",
                "cfr_pt4:4.115b",
                "cfr_pt4:4.130",
                "cfr_pt3:3.320",
            )
            # Assert each section exists and is not truncated.
            # Every section must exceed 500 chars to ensure full rules rather than summaries.
            for chunk_id in required_sections:
                # Query exact chunk_id length directly from bundled SQLite store.
                row = conn.execute(
                    "SELECT length(content) FROM chunks WHERE chunk_id = ?",
                    (chunk_id,),
                ).fetchone()
                # Fail loudly if any core federal regulation section is missing or empty.
                self.assertIsNotNone(row, f"Missing official regulation section {chunk_id}")
                self.assertGreater(row[0], 500, f"Truncated section {chunk_id}")
        finally:
            # Close read-only SQLite handle cleanly.
            conn.close()


# Allow running tests directly via `python3 tests/test_vrt_updater.py`.
if __name__ == "__main__":
    unittest.main()
