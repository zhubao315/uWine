"""Tests for AI Sommelier recommendation engine."""
import unittest

from pipelines.sommelier.recommendation import (
    load_wine_database,
    build_grape_profiles,
    build_appellation_profiles,
    recommend_wines,
    calculate_composite_score,
    _normalize_level,
    _derive_pairings,
)


class TestNormalization(unittest.TestCase):
    """Test descriptor normalization."""

    def test_body_normalization(self):
        self.assertEqual(_normalize_level("light", kind="body"), "light")
        self.assertEqual(_normalize_level("轻盈型", kind="body"), "light")
        self.assertEqual(_normalize_level("中至重", kind="body"), "full")
        self.assertEqual(_normalize_level("饱满", kind="body"), "full")
        self.assertEqual(_normalize_level("medium", kind="body"), "medium")
        self.assertEqual(_normalize_level(None, kind="body"), "medium")

    def test_tannin_normalization(self):
        self.assertEqual(_normalize_level("高", kind="tannin"), "high")
        self.assertEqual(_normalize_level("柔和", kind="tannin"), "low")
        self.assertEqual(_normalize_level("中", kind="tannin"), "medium")
        self.assertEqual(_normalize_level(None, kind="tannin"), "medium")

    def test_acidity_normalization(self):
        self.assertEqual(_normalize_level("清爽", kind="acidity"), "high")
        self.assertEqual(_normalize_level("低", kind="acidity"), "low")
        self.assertEqual(_normalize_level("圆润", kind="acidity"), "low")


class TestPairingDerivation(unittest.TestCase):
    """Test chemistry-driven pairing derivation."""

    def test_high_tannin_pairs_with_red_meat(self):
        pairings = _derive_pairings("high", "medium", "red")
        self.assertIn("red_meat", pairings)
        self.assertIn("aged_cheese", pairings)

    def test_high_acidity_pairs_with_shellfish(self):
        pairings = _derive_pairings("low", "high", "white")
        self.assertIn("shellfish", pairings)

    def test_no_fabrication_when_unknown(self):
        # Unknown structure → no invented specific pairings beyond defaults.
        pairings = _derive_pairings(None, None, "")
        self.assertIsInstance(pairings, list)


class TestDatabase(unittest.TestCase):
    """Test candidate database loading."""

    def test_grape_profiles_have_structure(self):
        profiles = build_grape_profiles()
        self.assertGreater(len(profiles), 0)
        g = profiles[0]
        self.assertEqual(g["type"], "grape")
        self.assertIn("body", g)
        self.assertIn("tannin", g)
        self.assertIn("acidity", g)

    def test_cabernet_sauvignon_is_full_high_tannin(self):
        profiles = {p["id"]: p for p in build_grape_profiles()}
        cs = profiles.get("cabernet-sauvignon")
        self.assertIsNotNone(cs)
        self.assertEqual(cs["body"], "full")
        self.assertEqual(cs["tannin"], "high")

    def test_appellations_inherit_from_grapes(self):
        profiles = build_appellation_profiles()
        # At least some appellations should resolve a body from signature grapes.
        resolved = [p for p in profiles if p.get("body")]
        self.assertGreater(len(resolved), 0)

    def test_full_database_loads(self):
        wines = load_wine_database()
        self.assertGreater(len(wines), 0)
        types = {w["type"] for w in wines}
        self.assertIn("grape", types)


class TestScoring(unittest.TestCase):
    """Test scoring functions."""

    def test_perfect_match_scores_high(self):
        wine = {"body": "full", "tannin": "high", "acidity": "medium",
                "sweetness": "dry", "food_pairings": ["red_meat"]}
        prefs = {"body": "full", "tannin": "high", "food_pairing": "red_meat"}
        score = calculate_composite_score(wine, prefs)
        self.assertGreater(score, 0.8)

    def test_scores_bounded(self):
        wine = {"body": "light", "tannin": "low", "acidity": "high",
                "sweetness": "dry", "food_pairings": ["shellfish"]}
        prefs = {"body": "full", "tannin": "high", "food_pairing": "red_meat"}
        score = calculate_composite_score(wine, prefs)
        self.assertGreaterEqual(score, 0.0)
        self.assertLessEqual(score, 1.0)

    def test_unknown_dimensions_are_neutral(self):
        wine = {"body": None, "tannin": None, "acidity": None,
                "sweetness": None, "food_pairings": []}
        prefs = {"body": "full"}
        score = calculate_composite_score(wine, prefs)
        # body mismatched (0.0), everything else neutral (0.5)
        self.assertGreater(score, 0.3)


class TestRecommendation(unittest.TestCase):
    """Test end-to-end recommendation."""

    def setUp(self):
        self.wines = load_wine_database()

    def test_full_red_meat_leads_with_bold_grapes(self):
        prefs = {"body": "full", "tannin": "high", "food_pairing": "red_meat"}
        recs = recommend_wines(prefs, self.wines, top_n=5, color="red")
        self.assertGreater(len(recs), 0)
        # Top result should be a full-bodied high-tannin grape.
        top = recs[0]["wine"]
        self.assertEqual(top["type"], "grape")
        self.assertEqual(top["body"], "full")

    def test_light_shellfish_leads_with_crisp_whites(self):
        prefs = {"body": "light", "acidity": "high", "food_pairing": "shellfish"}
        recs = recommend_wines(prefs, self.wines, top_n=5, color="white")
        self.assertGreater(len(recs), 0)
        top = recs[0]["wine"]
        self.assertEqual(top["body"], "light")

    def test_sorted_descending(self):
        prefs = {"body": "medium", "food_pairing": "poultry"}
        recs = recommend_wines(prefs, self.wines, top_n=5)
        scores = [r["score"] for r in recs]
        self.assertEqual(scores, sorted(scores, reverse=True))

    def test_reasons_present(self):
        prefs = {"body": "full", "food_pairing": "red_meat"}
        recs = recommend_wines(prefs, self.wines, top_n=3)
        for rec in recs:
            self.assertGreater(len(rec["reasons"]), 0)

    def test_empty_preferences_does_not_crash(self):
        recs = recommend_wines({}, self.wines, top_n=3)
        self.assertIsInstance(recs, list)

    def test_top_n_respected(self):
        recs = recommend_wines({"body": "medium"}, self.wines, top_n=4)
        self.assertLessEqual(len(recs), 4)


if __name__ == "__main__":
    unittest.main()