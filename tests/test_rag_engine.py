"""Unit tests for the MatchmakerEngine, TRL alignment, RAG evidence, and persistence."""

import json
import tempfile
import unittest
from pathlib import Path

from patent_matchmaker import IndustryNeed, MatchmakerEngine, ResearchAsset, SAMPLE_ASSETS, SAMPLE_NEEDS


class TestRagEngine(unittest.TestCase):
    def setUp(self) -> None:
        self.engine = MatchmakerEngine()
        self.engine.index_assets(SAMPLE_ASSETS)

    def test_ranks_relevant_battery_patent_first(self) -> None:
        results = self.engine.match(SAMPLE_NEEDS[0], top_k=3)
        self.assertGreaterEqual(len(results), 1)
        self.assertEqual(results[0].asset.id, "ITB-PAT-2026-001")
        self.assertGreater(results[0].overall_score, 0.3)
        self.assertTrue(results[0].evidence_chunks)

    def test_indonesian_query_matches_wastewater_patent(self) -> None:
        need = IndustryNeed(
            id="need-id",
            company="PT Sandang Bersih",
            sector="Textile & Apparel",
            problem_statement="Kami membutuhkan membran filtrasi untuk limbah cair pewarna tekstil dan logam berat.",
            target_trl=7,
        )
        results = self.engine.match(need, top_k=3)
        self.assertGreaterEqual(len(results), 1)
        self.assertEqual(results[0].asset.id, "ITB-PAT-2026-002")

    def test_filters_by_min_trl_and_asset_type(self) -> None:
        results = self.engine.match(
            "low-carbon geopolymer cement fly ash concrete",
            top_k=5,
            min_trl=6,
            asset_types=["patent"],
        )
        # UGM-RES-2026-005 is asset_type='research', so it must be excluded.
        for res in results:
            self.assertEqual(res.asset.asset_type, "patent")
            self.assertGreaterEqual(res.asset.trl, 6)

    def test_rag_brief_includes_grounded_citations_and_markdown(self) -> None:
        brief = self.engine.generate_rag_brief(SAMPLE_NEEDS[1], top_k=2)
        self.assertEqual(brief.matches[0].asset.id, "ITB-PAT-2026-002")
        self.assertGreaterEqual(len(brief.grounded_citations), 1)
        self.assertEqual(brief.grounded_citations[0]["asset_id"], "ITB-PAT-2026-002")
        md = brief.to_markdown()
        self.assertIn("ITB-PAT-2026-002", md)
        self.assertIn("Grounded Evidence", md)

    def test_empty_and_no_match_edge_cases(self) -> None:
        empty_engine = MatchmakerEngine()
        self.assertEqual(empty_engine.match("battery recycling"), [])

        with self.assertRaises(ValueError):
            self.engine.match("   ")

        brief = self.engine.generate_rag_brief("quantum teleportation superconductor spaceship", min_trl=8)
        self.assertEqual(brief.matches, [])
        self.assertIn("No indexed university patents", brief.executive_summary)

    def test_model_validation(self) -> None:
        with self.assertRaises(ValueError):
            ResearchAsset(
                id="bad-trl",
                title="Invalid TRL",
                asset_type="patent",
                university="ITB",
                lab_or_faculty="Lab",
                inventors=[],
                trl=10,
                sectors=[],
                keywords=[],
                abstract="Test",
                claims_or_findings=[],
            )
        with self.assertRaises(ValueError):
            IndustryNeed(
                id="empty",
                company="PT Test",
                sector="Energy",
                problem_statement="   ",
            )

    def test_save_and_reload_catalog_json(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            catalog_file = Path(tmp) / "catalog.json"
            self.engine.save_catalog(catalog_file)
            loaded_raw = json.loads(catalog_file.read_text(encoding="utf-8"))
            self.assertEqual(len(loaded_raw), len(SAMPLE_ASSETS))

            reloaded = MatchmakerEngine.from_json_file(catalog_file)
            res = reloaded.match("Edge-AI vibration sensor predictive maintenance", top_k=1)
            self.assertEqual(res[0].asset.id, "ITB-RES-2026-003")


if __name__ == "__main__":
    unittest.main()
