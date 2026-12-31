#!/usr/bin/env python3
"""
PROGRAM:       tests/test_vrt_m2.py - Milestone M2 unit tests for RAG, Ingestion & Doc Viewer.
PROGRAMMER:    Magi 3 (antigravity)
LAST MODIFIED: 2026-12-31
PURPOSE:       Verifies static snapshot ingestion (PACT Act, M21-1, § 4.85), eCFR XML
               parsing (<TFOOT> SMC-K footnotes & multi-DC linking), layperson synonym
               search ("ringing in my ears", "knees buckle", "high blood pressure"),
               punctuation-safe FTS5 queries, and XSS-safe HTML document highlighting.
"""

from __future__ import annotations

from pathlib import Path
import sqlite3
import unittest

from vrt.doc_viewer import build_doc_card, highlight_verbatim_html
from vrt.ingest import ingest_ecfr_xml_bytes, ingest_static_snapshots
from vrt.rag import init_corpus_db, sanitize_fts5_query, search_corpus


# Minimal synthetic eCFR Part 4 XML testing <DIV8>, <TFOOT> SMC-K, and § 4.130 multi-DCs.
SAMPLE_ECFR_XML = b"""<?xml version="1.0" encoding="UTF-8"?>
<DIV5 TYPE="PART" N="4">
  <DIV8 TYPE="SECTION" N="4.71a">
    <HEAD>4.71a Schedule of ratings - musculoskeletal system.</HEAD>
    <P>5257 Knee, other impairment of: Recurrent subluxation or instability.</P>
    <P>5260 Leg, limitation of flexion of.</P>
  </DIV8>
  <DIV8 TYPE="SECTION" N="4.115b">
    <HEAD>4.115b Ratings of the genitourinary system - dysfunctions.</HEAD>
    <P>7522 Erectile dysfunction 0.</P>
    <TFOOT><P>1 Review for entitlement to special monthly compensation under 3.350.</P></TFOOT>
  </DIV8>
  <DIV8 TYPE="SECTION" N="4.130">
    <HEAD>4.130 Schedule of ratings - mental disorders.</HEAD>
    <P>9411 Posttraumatic stress disorder. General Rating Formula for Mental Disorders.</P>
  </DIV8>
</DIV5>
"""


class TestVRTMilestone2(unittest.TestCase):
    """Comprehensive unit tests for VRT Milestone M2 RAG, ingestion, and doc viewer."""

    def setUp(self) -> None:
        """Create an in-memory SQLite corpus populated with static snapshots + sample XML."""
        self.db = sqlite3.connect(":memory:")
        init_corpus_db(self.db)
        resources_dir = Path(__file__).resolve().parent.parent / "resources"
        self.static_count = ingest_static_snapshots(resources_dir, self.db)
        self.xml_count = ingest_ecfr_xml_bytes(SAMPLE_ECFR_XML, 4, "2026-12-31", self.db)

    def tearDown(self) -> None:
        """Close the in-memory SQLite database cleanly."""
        self.db.close()

    def test_ingestion_counts_and_tfoot_preservation(self) -> None:
        """Verify static JSONs and eCFR XML <TFOOT> SMC-K footnotes are ingested."""
        self.assertGreaterEqual(self.static_count, 10)
        self.assertEqual(self.xml_count, 3)

        # Verify DC 7522 preserves the <TFOOT> SMC-K footnote.
        hits = search_corpus("7522", self.db)
        self.assertTrue(hits)
        self.assertIn("special monthly compensation", hits[0].content.lower())

    def test_layperson_queries_resolve_exact_dcs(self) -> None:
        """Verify 80-year-old plain-language queries find the exact VA rules and DCs."""
        # "ringing in my ears" -> DC 6260 Tinnitus.
        tinnitus_hits = search_corpus("ringing in my ears", self.db)
        self.assertTrue(any("6260" in h.cfr_ref or "Tinnitus" in h.title for h in tinnitus_hits))

        # "my knees buckle" -> DC 5257 Recurrent subluxation or instability.
        knee_hits = search_corpus("my knees buckle", self.db)
        self.assertTrue(any("5257" in h.content for h in knee_hits))

        # "Agent Orange high blood pressure" -> PACT Act Hypertension.
        htn_hits = search_corpus("Agent Orange high blood pressure", self.db)
        self.assertTrue(any("Hypertension" in h.content for h in htn_hits))

        # "BDD 180 days" -> Active-Duty BDD program.
        bdd_hits = search_corpus("BDD 180 days", self.db)
        self.assertTrue(any("Benefits Delivery at Discharge" in h.title for h in bdd_hits))

    def test_fts5_punctuation_and_boolean_safety(self) -> None:
        """Verify dots, hyphens, and OR/AND/NOT never raise sqlite3.OperationalError."""
        expr = sanitize_fts5_query("38 CFR 4.71a M21-1 AND NOT * (knee)?")
        self.assertIn('"4.71a"', expr)
        self.assertIn('"M21-1"', expr)
        res = search_corpus("38 CFR 4.71a M21-1 AND NOT * (knee)?", self.db)
        self.assertIsInstance(res, list)

    def test_doc_viewer_html_highlights_and_xss_escape(self) -> None:
        """Verify <mark> highlighting works and untrusted angle brackets are escaped."""
        # Verify <mark> highlighting works and untrusted angle brackets are escaped.
        # Ensure injected <script> tags are escaped as literal text.
        rendered = highlight_verbatim_html("Test <script>alert(1)</script> painful motion.", ["painful motion"])
        self.assertNotIn("<script>", rendered)
        self.assertIn('<mark class="vrt-cite">painful motion</mark>', rendered)

        # Build a DocCard from a retrieved tinnitus chunk and confirm HTML highlight output.
        hits = search_corpus("6260", self.db)
        card = build_doc_card(hits[0], highlight_phrases=["Tinnitus"])
        self.assertEqual(card.kind, "html_text")
        self.assertIn("<mark", card.html_body)


# Allow running tests directly via `python3 tests/test_vrt_m2.py`.
if __name__ == "__main__":
    unittest.main()
