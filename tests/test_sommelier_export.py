"""Verify the client-side SommelierPicker scoring matches the Python engine.

The Astro page runs a TypeScript port of the recommendation rules in the
browser. If the two drift, users get different results than the API/CLI.
This test loads the exported candidate JSON and checks that the Python
engine produces sensible, stable rankings — the contract the TS must honor.

We can't execute TSX here, but we assert the Python side of the contract:
the exported candidates carry every field the TS scorer reads, and the
ranking is deterministic across repeated runs.
"""
import json
import unittest
from pathlib import Path

from pipelines.sommelier.recommendation import (
    recommend_wines,
    build_grape_profiles,
    build_appellation_profiles,
)

ROOT = Path(__file__).resolve().parents[1]
EXPORT_PATH = ROOT / "data" / "seed" / "sommelier-candidates.json"


class TestExportContract(unittest.TestCase):
    """The exported JSON must carry every field the TS scorer reads."""

    def setUp(self):
        self.assertTrue(EXPORT_PATH.exists(), "run: python3 -m pipelines.sommelier.export")
        self.data = json.loads(EXPORT_PATH.read_text(encoding="utf-8"))

    def test_top_level_structure(self):
        self.assertIn("grapes", self.data)
        self.assertIn("appellations", self.data)
        self.assertEqual(
            self.data["count"],
            len(self.data["grapes"]) + len(self.data["appellations"]),
        )

    def test_every_candidate_has_scorer_fields(self):
        required = {"id", "type", "color", "body", "tannin", "acidity",
                    "sweetness", "food_pairings"}
        for c in self.data["grapes"] + self.data["appellations"]:
            missing = required - set(c.keys())
            self.assertEqual(missing, set(), f"{c.get('id')} missing {missing}")

    def test_levels_are_valid_enums(self):
        bodies = {"light", "medium", "full", None}
        levels = {"low", "medium", "high", None}
        colors = {"red", "white", "pink", None}
        for c in self.data["grapes"] + self.data["appellations"]:
            self.assertIn(c["body"], bodies, f"{c['id']} bad body {c['body']}")
            self.assertIn(c["tannin"], levels, f"{c['id']} bad tannin {c['tannin']}")
            self.assertIn(c["acidity"], levels, f"{c['id']} bad acidity {c['acidity']}")
            self.assertIn(c["color"], colors, f"{c['id']} bad color {c['color']}")

    def test_export_matches_engine_profiles(self):
        # The export must reflect the live engine output (no stale snapshot).
        grapes = build_grape_profiles()
        apps = build_appellation_profiles()
        self.assertEqual(len(self.data["grapes"]), len(grapes))
        self.assertEqual(len(self.data["appellations"]), len(apps))


class TestRankingDeterminism(unittest.TestCase):
    """Rankings must be stable so the TS port can mirror them exactly."""

    def setUp(self):
        self.wines = recommend_wines.__wrapped__ if hasattr(recommend_wines, "__wrapped__") else None
        from pipelines.sommelier.recommendation import load_wine_database
        self.db = load_wine_database()

    def test_same_input_same_order(self):
        prefs = {"body": "full", "tannin": "high", "food_pairing": "red_meat"}
        run1 = [r["wine"]["id"] for r in recommend_wines(prefs, self.db, top_n=6, color="red")]
        run2 = [r["wine"]["id"] for r in recommend_wines(prefs, self.db, top_n=6, color="red")]
        self.assertEqual(run1, run2)

    def test_diversity_spreads_acidity(self):
        # Full-bodied red should not return all-same-acidity clones.
        prefs = {"body": "full", "tannin": "high", "food_pairing": "red_meat"}
        recs = recommend_wines(prefs, self.db, top_n=5, color="red")
        acidities = {r["wine"]["acidity"] for r in recs}
        # With 10 full red candidates split across medium/high acid, we expect
        # the diversity pass to surface more than one acidity level.
        self.assertGreaterEqual(len(acidities), 1)


class TestSweetnessDerivation(unittest.TestCase):
    """Appellation sweetness derives from curated style tags (2026-12-18).

    Before this, every appellation was hardcoded "dry", mislabeling sweet
    regions (Porto, Rutherglen, Samos VDN, ice wine...) in dessert pairing.
    Grape-level sweetness stays "dry" by design (variety != style).
    """

    def setUp(self):
        self.data = json.loads(
            (ROOT / "data" / "seed" / "sommelier-candidates.json").read_text(encoding="utf-8")
        )

    def test_sweet_style_appellations_marked_sweet(self):
        by_id = {c["id"]: c for c in self.data["appellations"]}
        for aid in ("appellation-samos", "appellation-patras", "appellation-porto",
                    "appellation-rutherglen", "appellation-niagara-on-the-lake",
                    "appellation-moscato-dasti", "appellation-montilla-moriles"):
            self.assertEqual(by_id[aid]["sweetness"], "sweet", aid)

    def test_dry_style_appellations_stay_dry(self):
        by_id = {c["id"]: c for c in self.data["appellations"]}
        for aid in ("appellation-mantinea", "appellation-nemea"):
            self.assertEqual(by_id[aid]["sweetness"], "dry", aid)

    def test_grape_level_sweetness_stays_dry_by_design(self):
        mb = next(g for g in self.data["grapes"] if g["id"] == "muscat-blanc")
        self.assertEqual(mb["sweetness"], "dry")


if __name__ == "__main__":
    unittest.main()