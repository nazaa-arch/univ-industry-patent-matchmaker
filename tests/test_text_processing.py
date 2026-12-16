"""Unit tests for bilingual text normalization, synonym expansion, and subword embeddings."""

import unittest

from patent_matchmaker.text_processing import (
    cosine_dense,
    cosine_sparse,
    hashed_subword_embedding,
    light_stem,
    tokenize,
)


class TestTextProcessing(unittest.TestCase):
    def test_tokenize_removes_stopwords_and_stems(self) -> None:
        tokens = tokenize("We are seeking a novel system for recycling batteries")
        self.assertNotIn("are", tokens)
        self.assertNotIn("for", tokens)
        self.assertIn("recycl", tokens)
        self.assertIn("battery", tokens)

    def test_bilingual_indonesian_synonym_expansion(self) -> None:
        tokens = tokenize("Teknologi daur ulang baterai kendaraan listrik dan katoda")
        self.assertIn("recycle", tokens)
        self.assertIn("battery", tokens)

    def test_light_stem_preserves_short_words(self) -> None:
        self.assertEqual(light_stem("gas"), "gas")
        self.assertEqual(light_stem("co2"), "co2")
        self.assertEqual(light_stem("batteries"), "battery")

    def test_hashed_subword_embedding_similarity(self) -> None:
        v_battery = hashed_subword_embedding("lithium-ion battery cathode recycling")
        v_baterai = hashed_subword_embedding("daur ulang baterai lithium katoda")
        v_unrelated = hashed_subword_embedding("chitosan textile dye wastewater membrane")
        self.assertEqual(len(v_battery), 128)
        self.assertGreater(cosine_dense(v_battery, v_baterai), cosine_dense(v_battery, v_unrelated))

    def test_cosine_edge_cases(self) -> None:
        self.assertEqual(cosine_dense([], []), 0.0)
        self.assertEqual(cosine_sparse({}, {"a": 1.0}), 0.0)
        self.assertAlmostEqual(cosine_sparse({"a": 2.0}, {"a": 5.0}), 1.0, places=6)


if __name__ == "__main__":
    unittest.main()
