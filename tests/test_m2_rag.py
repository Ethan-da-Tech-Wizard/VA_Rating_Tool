# ==============================================================================
# PROGRAM:       tests/test_m2_rag.py - Tests for eCFR Ingestion & FTS5 RAG
# PROGRAMMER:    Magi 4 (antigravity)
# LAST MODIFIED: 2026-12-31
# PURPOSE:       Verifies Milestone M2 corpus ingestion and FTS5 search:
#                - Parses real eCFR <DIV8 TYPE="SECTION"> XML with <TABLE class="gpo_table">
#                - Verifies 1-to-many chunk_dcs mapping (e.g., 4.130 shared table)
#                - Verifies re-ingestion updates in-place with zero FTS5 duplicate rows
#                - Verifies FTS5 queries with '.', '-', and ranges never crash
#                - Verifies layperson synonym expansion and verify_citations() gate
# ==============================================================================
"""Unit Tests for Milestone M2 eCFR Ingestion and FTS5 Hybrid Search.

Validates:
- eCFR XML parsing (<DIV8>, <TABLE class="gpo_table">, <FP-2>) and chunk_dcs.
- External-content FTS5 re-ingestion with zero duplicate rows.
- Safe FTS5 query quoting, layperson synonyms, and citation verification.
- All-era and active-duty BDD / Guard / Reserve pathway coverage.
"""

import tempfile
import unittest
from pathlib import Path

from vrt.ecfr_ingest import init_knowledge_db, parse_ecfr_xml_into_db
from vrt.rag_engine import sanitize_fts5_query, search_corpus, verify_citations
from vrt.smc_and_presumptives import screen_presumptives, screen_service_member_pathway

# Synthetic eCFR Title 38 Part 4 XML matching official <DIV8> and <TABLE class="gpo_table">
SAMPLE_ECFR_XML = b"""<?xml version="1.0" encoding="UTF-8"?>
<DIV5 N="4" TYPE="PART">
  <DIV6 N="B" TYPE="SUBPART">
    <DIV8 N="4.71a" TYPE="SECTION">
      <HEAD>Schedule of ratings-musculoskeletal system.</HEAD>
      <DIV class="gpotbl_div">
        <TABLE class="gpo_table">
          <TBODY>
            <TR><TD>5260 Leg, limitation of flexion of: Flexion limited to 15 degrees</TD><TD>30</TD></TR>
            <TR><TD>5261 Leg, limitation of extension of: Extension limited to 20 degrees</TD><TD>30</TD></TR>
          </TBODY>
        </TABLE>
      </DIV>
    </DIV8>
    <DIV8 N="4.130" TYPE="SECTION">
      <HEAD>Schedule of ratings-mental disorders.</HEAD>
      <EXTRACT>
        <FP-2>9411 Posttraumatic stress disorder.</FP-2>
        <FP-2>9400 Generalized anxiety disorder.</FP-2>
      </EXTRACT>
      <DIV class="gpotbl_div">
        <TABLE class="gpo_table">
          <TBODY>
            <TR><TD>Occupational and social impairment, with deficiencies in most areas</TD><TD>70</TD></TR>
          </TBODY>
        </TABLE>
      </DIV>
    </DIV8>
  </DIV6>
</DIV5>
"""


class TestM2CorpusAndRAG(unittest.TestCase):
    """Verifies eCFR XML ingestion, FTS5 safety, and anti-hallucination citation gate."""

    def test_ecfr_ingest_and_no_duplicate_fts_rows(self) -> None:
        """Ingesting twice must update in place with zero duplicate FTS5 rows."""
        with tempfile.TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "vrt_knowledge.db"
            conn = init_knowledge_db(db_path)
            n1 = parse_ecfr_xml_into_db(SAMPLE_ECFR_XML, conn, part_num=4, effective_date="2026-08-27")
            n2 = parse_ecfr_xml_into_db(SAMPLE_ECFR_XML, conn, part_num=4, effective_date="2026-12-31")
            self.assertEqual(n1, 2)
            self.assertEqual(n2, 2)

            # Confirm external-content FTS5 has exactly 2 rows, not 4
            fts_count = conn.execute("SELECT COUNT(*) FROM chunks_fts").fetchone()[0]
            self.assertEqual(fts_count, 2)

            # Confirm 1-to-many chunk_dcs captured both 9411 and 9400 on 4.130
            dcs = {r[0] for r in conn.execute("SELECT diagnostic_code FROM chunk_dcs WHERE chunk_id='vasrd:4.130'").fetchall()}
            self.assertIn("9411", dcs)
            self.assertIn("9400", dcs)
            conn.close()

    def test_fts5_dotted_and_hyphenated_queries_never_crash(self) -> None:
        """Queries containing '4.71a', 'M21-1', and '5260-5261' must succeed safely."""
        self.assertIn('"4.71a"', sanitize_fts5_query("38 CFR 4.71a M21-1 5260-5261"))
        with tempfile.TemporaryDirectory() as tmp:
            # Initialize temporary SQLite knowledge DB and ingest synthetic Part 4 XML
            conn = init_knowledge_db(Path(tmp) / "vrt_knowledge.db")
            parse_ecfr_xml_into_db(SAMPLE_ECFR_XML, conn, part_num=4, effective_date="2026-08-27")

            # Dotted section and hyphenated DC range queries must return 4.71a
            hits = search_corpus("38 CFR 4.71a knee 5260-5261", conn)
            self.assertTrue(len(hits) >= 1)
            self.assertEqual(hits[0].chunk_id, "vasrd:4.71a")

            # Layperson synonym expansion ("stress" -> 9411 4.130)
            hits_ptsd = search_corpus("stress nightmares", conn)
            self.assertTrue(any(h.chunk_id == "vasrd:4.130" for h in hits_ptsd))

            # Anti-hallucination citation gate rejects empty lists and fake IDs
            self.assertFalse(verify_citations([], [], hits))
            self.assertFalse(verify_citations(["fake:999"], [("fake:999", "some text over twenty chars")], hits))
            self.assertTrue(
                verify_citations(
                    ["vasrd:4.71a"],
                    [("vasrd:4.71a", "5260 Leg, limitation of flexion of")],
                    hits,
                )
            )
            conn.close()

    def test_all_era_and_active_duty_bdd_coverage(self) -> None:
        """Verify BDD active duty, Guard/Reserve LOD, Gulf War MUCMI, Radiation, POW, and 1-year chronic."""
        # 1. Active duty inside the 180-90 day BDD window
        bdd = screen_service_member_pathway("active_duty", days_until_separation=120)
        self.assertTrue(any("BDD" in a.title for a in bdd))

        # 2. National Guard & Reserve Line-of-Duty (LOD) rules
        guard = screen_service_member_pathway("reserve_guard")
        self.assertTrue(any("Line-of-Duty" in a.title for a in guard))

        # 3. Gulf War MUCMI, Radiation, Former POW, and All-Era 1-Year Chronic Diseases
        self.assertTrue(any("MUCMI" in m.program for m in screen_presumptives("gulf")))
        self.assertTrue(any("Radiation" in m.program for m in screen_presumptives("atomic")))
        self.assertTrue(any("POW" in m.program for m in screen_presumptives("pow")))
        self.assertTrue(any("1 Year" in m.program for m in screen_presumptives("all")))


if __name__ == "__main__":
    unittest.main()
