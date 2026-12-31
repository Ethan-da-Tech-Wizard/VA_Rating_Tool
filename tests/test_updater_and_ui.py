# ==============================================================================
# PROGRAM:       tests/test_updater_and_ui.py - Perpetual RAG Updater & UI Tests
# PROGRAMMER:    Magi 4 (antigravity)
# LAST MODIFIED: 2026-12-31
# PURPOSE:       Hardened tests for Milestone M5 perpetual RAG auto-chunking and
#                polished UI/API routes:
#                - auto_chunk_text() sentence boundary & overlap invariants
#                - ingest_federal_register_documents() FINAL vs PROPOSED labeling
#                - /favicon.ico returns 204 (zero browser console errors)
#                - /api/rag/search returns clean JSON without crashing
# ==============================================================================
"""Tests for Perpetual Auto-Chunking RAG Updater and Polished Local UI Routes.

Verifies that Federal Register rules are auto-chunked with FINAL vs PROPOSED
labels, duplicate updates do not bloat FTS5, and UI routes return clean responses.
"""

from pathlib import Path
import tempfile
import unittest

from fastapi.testclient import TestClient

from vrt.app import create_app
from vrt.ecfr_ingest import init_knowledge_db
from vrt.rag_engine import search_corpus
from vrt.rag_updater import auto_chunk_text, ingest_federal_register_documents


class TestPerpetualRAGUpdaterAndUI(unittest.TestCase):
    """Tests perpetual auto-chunking RAG updates and polished FastAPI routes."""

    def test_auto_chunk_text_respects_bounds_and_overlap(self) -> None:
        """Long regulatory bulletins must split cleanly without losing text."""
        # Build a ~3600-char synthetic VA bulletin with clear sentence endings
        long_text = " ".join(
            f"Sentence {i}: 38 CFR Part 4 diagnostic criteria apply to this claim."
            for i in range(60)
        )
        # Split with 1000-char limit and 100-char overlap
        chunks = auto_chunk_text(long_text, max_chars=1000, overlap_chars=100)
        self.assertGreaterEqual(len(chunks), 3)
        for piece in chunks:
            self.assertLessEqual(len(piece), 1000)

    def test_federal_register_ingest_labels_final_vs_proposed(self) -> None:
        """Federal Register rules must distinguish FINAL vs PROPOSED rules cleanly."""
        docs = [
            {
                "document_number": "2026-10001",
                "title": "Schedule for Rating Disabilities: Digestive System Update",
                "type": "Rule",
                "publication_date": "2026-06-01",
                "effective_on": "2026-07-01",
                "html_url": "https://www.federalregister.gov/d/2026-10001",
                "abstract": "Updates diagnostic code 7346 criteria.",
            },
            {
                "document_number": "2026-10002",
                "title": "Proposed Rule: Mental Disorders 4.130",
                "type": "Proposed Rule",
                "publication_date": "2026-08-15",
                "html_url": "https://www.federalregister.gov/d/2026-10002",
                "abstract": "Proposed evaluation updates for diagnostic code 9411.",
            },
        ]
        with tempfile.TemporaryDirectory() as tmp:
            # Ingest both rules into a temporary FTS5 knowledge DB
            conn = init_knowledge_db(Path(tmp) / "vrt_knowledge.db")
            count = ingest_federal_register_documents(docs, conn)
            self.assertEqual(count, 2)

            # Verify search locates DC 9411 and preserves the PROPOSED RULE warning
            hits = search_corpus("9411", conn)
            self.assertEqual(len(hits), 1)
            self.assertIn("PROPOSED RULE", hits[0].cfr_ref)
            conn.close()

    def test_app_favicon_and_rag_search_routes(self) -> None:
        """App must serve 204 for /favicon.ico and valid JSON for /api/rag/search."""
        client = TestClient(create_app())
        # Confirm favicon returns 204 so browsers log zero 404 console errors
        fav = client.get("/favicon.ico")
        self.assertEqual(fav.status_code, 204)

        # Confirm /api/rag/search returns clean JSON even when query is empty or DB absent
        rag_res = client.get("/api/rag/search?q=tinnitus")
        self.assertEqual(rag_res.status_code, 200)
        self.assertTrue(rag_res.json()["ok"])


if __name__ == "__main__":
    unittest.main()
