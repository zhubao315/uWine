"""R17 tasting terminology expansion acceptance tests (2026-12-18).

Covers:
- The knowledge index terminology table covers all tasting framework field labels.
- No duplicate terms.
- Framework-derived terms have honest definitions (no fabricated claims).
"""

import json
import re
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
KNOWLEDGE_INDEX = REPO / "apps" / "site" / "src" / "pages" / "knowledge" / "index.astro"
SOMMELIER_ADVICE = REPO / "data" / "seed" / "sommelier-advice.json"


class TerminologyCoverageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.src = KNOWLEDGE_INDEX.read_text(encoding="utf-8")
        advice = json.loads(SOMMELIER_ADVICE.read_text(encoding="utf-8"))
        cls.framework = advice.get("tasting_framework", {})

    def _framework_labels(self):
        labels = set()
        for section in self.framework.values():
            for f in section.get("fields", []):
                labels.add(f["label"])
        return labels

    def _table_terms(self):
        # Extract terms from the astro array: ['term', 'definition'],
        return set(re.findall(r"\['([^']+)',\s*'", self.src))

    def test_all_framework_labels_in_table(self):
        """Every tasting framework field label must appear in the glossary table."""
        framework = self._framework_labels()
        table = self._table_terms()
        # Framework labels like "一类香气（果/花/植物）" map to table terms like "一类香气"
        # Some framework labels are shortened in the table: 强度→香气强度, 状态→香气状态, 平衡度→平衡
        alias_map = {"强度": "香气强度", "状态": "香气状态", "平衡度": "平衡"}
        missing = []
        for label in framework:
            short = label.split("（")[0]  # strip parenthetical
            aliased = alias_map.get(short, short)
            if label not in table and short not in table and aliased not in table:
                missing.append(label)
        self.assertEqual(missing, [], f"framework labels missing from table: {missing}")

    def test_no_duplicate_terms(self):
        terms = re.findall(r"\['([^']+)',\s*'", self.src)
        seen = set()
        dupes = []
        for t in terms:
            if t in seen:
                dupes.append(t)
            seen.add(t)
        self.assertEqual(dupes, [], f"duplicate terms: {dupes}")

    def test_minimum_term_count(self):
        """Table should have at least 30 terms (20 original + expansion)."""
        terms = re.findall(r"\['([^']+)',\s*'", self.src)
        self.assertGreaterEqual(len(terms), 30)

    def test_definitions_not_empty(self):
        """Every term must have a non-empty definition."""
        pairs = re.findall(r"\['([^']+)',\s*'([^']*)'\]", self.src)
        for term, defn in pairs:
            self.assertGreater(len(defn), 3, f"term '{term}' has empty/too-short definition")

    def test_no_fabricated_claims_in_definitions(self):
        """Definitions must not contain quality/price/rating claims."""
        pairs = re.findall(r"\['([^']+)',\s*'([^']*)'\]", self.src)
        forbidden = ["最好", "最佳品质", "价格", "评分", "获奖", "满分"]
        for term, defn in pairs:
            for f in forbidden:
                self.assertNotIn(f, defn, f"term '{term}' definition contains '{f}'")


if __name__ == "__main__":
    unittest.main()
