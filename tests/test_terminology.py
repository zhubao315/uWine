"""Tasting terminology acceptance tests.

R17 (2026-12-18) covered the inline glossary table on the knowledge index.
R33 moved the terminology lock to data/curated/glossary.json and expanded it to
a bilingual, alias-aware glossary, so the same honesty checks now run against
the data file.
"""

import json
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
GLOSSARY = REPO / "data" / "curated" / "glossary.json"
SOMMELIER_ADVICE = REPO / "data" / "seed" / "sommelier-advice.json"


class TerminologyCoverageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        data = json.loads(GLOSSARY.read_text(encoding="utf-8"))
        cls.terms = data["terms"]
        cls.meta = data["meta"]
        advice = json.loads(SOMMELIER_ADVICE.read_text(encoding="utf-8"))
        cls.framework = advice.get("tasting_framework", {})

    def _framework_labels(self):
        labels = set()
        for section in self.framework.values():
            for f in section.get("fields", []):
                labels.add(f["label"])
        return labels

    def test_all_framework_labels_in_glossary(self):
        """Every tasting framework field label must appear in the glossary."""
        table = {t["zh"] for t in self.terms}
        # Framework labels like "一类香气（果/花/植物）" map to glossary terms like "一类香气"
        # Some framework labels are shortened: 强度→香气强度, 状态→香气状态, 平衡度→平衡
        alias_map = {"强度": "香气强度", "状态": "香气状态", "平衡度": "平衡"}
        missing = []
        for label in self._framework_labels():
            short = label.split("（")[0]
            aliased = alias_map.get(short, short)
            if label not in table and short not in table and aliased not in table:
                missing.append(label)
        self.assertEqual(missing, [], f"framework labels missing from glossary: {missing}")

    def test_no_duplicate_terms(self):
        for key in ("id", "zh", "en"):
            values = [t[key] for t in self.terms]
            dupes = sorted({v for v in values if values.count(v) > 1})
            self.assertEqual(dupes, [], f"duplicate {key}: {dupes}")

    def test_minimum_term_count(self):
        self.assertGreaterEqual(len(self.terms), 45)

    def test_every_term_is_bilingual_with_aliases_list(self):
        for t in self.terms:
            self.assertTrue(t["en"].strip(), t["id"])
            self.assertIsInstance(t["aliases"], list, t["id"])

    def test_categories_declared(self):
        allowed = set(self.meta["categories"])
        for t in self.terms:
            self.assertIn(t["category"], allowed, t["id"])

    def test_definitions_not_empty(self):
        for t in self.terms:
            self.assertGreater(len(t["definition"]), 3, f"term '{t['zh']}' has empty/too-short definition")

    def test_no_fabricated_claims_in_definitions(self):
        """Definitions must not contain quality/price/rating claims."""
        forbidden = ["最好", "最佳品质", "价格", "评分", "获奖", "满分"]
        for t in self.terms:
            for f in forbidden:
                self.assertNotIn(f, t["definition"], f"term '{t['zh']}' definition contains '{f}'")


if __name__ == "__main__":
    unittest.main()
