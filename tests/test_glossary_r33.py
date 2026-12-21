"""R33 acceptance tests: bilingual glossary lock + search/knowledge wiring.

Data honesty checks live in tests/test_terminology.py; matching behaviour in
apps/site/tests/glossary.test.ts. These are integration contracts.
"""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "apps" / "site" / "src"
GLOSSARY = ROOT / "data" / "curated" / "glossary.json"
GLOSSARY_LIB = SITE / "lib" / "glossary.ts"
KNOWLEDGE_INDEX = SITE / "pages" / "knowledge" / "index.astro"
KNOWLEDGE_ARTICLE = SITE / "pages" / "knowledge" / "[id].astro"
SEARCH_INDEX = SITE / "pages" / "search-index.json.ts"
TASTING_LAB = SITE / "lib" / "tasting-lab.ts"
NODE_TEST = ROOT / "apps" / "site" / "tests" / "glossary.test.ts"


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


class TestGlossaryIntegration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(GLOSSARY.read_text(encoding="utf-8"))
        cls.terms = {t["zh"]: t for t in cls.data["terms"]}

    def test_files_exist(self):
        for path in (GLOSSARY, GLOSSARY_LIB, KNOWLEDGE_INDEX, KNOWLEDGE_ARTICLE, SEARCH_INDEX, NODE_TEST):
            self.assertTrue(path.is_file(), path)

    def test_search_index_includes_glossary_with_anchor_urls(self):
        source = read(SEARCH_INDEX)
        self.assertIn("getGlossary", source)
        self.assertIn("glossarySearchHay", source)
        self.assertIn("glossaryAnchor", source)
        self.assertIn("type: '术语'", source)
        self.assertIn("knowledge/#${glossaryAnchor(t.id)}", source)

    def test_knowledge_index_renders_from_data_with_stable_anchors(self):
        source = read(KNOWLEDGE_INDEX)
        self.assertIn("getGlossary", source)
        self.assertIn("glossaryAnchor(t.id)", source)
        self.assertIn("中英对照", source)
        self.assertNotIn("['单宁', '触感", source)

    def test_article_page_annotates_matched_terms(self):
        source = read(KNOWLEDGE_ARTICLE)
        self.assertIn("findGlossaryMatches", source)
        self.assertIn("glossaryAnchor(t.id)", source)
        self.assertIn("不代表逐段注解", source)
        self.assertIn("article-terms-heading", source)

    def test_matcher_is_honest_about_matching_rules(self):
        source = read(GLOSSARY_LIB)
        self.assertIn("word boundary", source)
        self.assertIn("does not match `cloak`", source)
        self.assertIn("ordered by first appearance", source)
        self.assertNotIn("fetch(", source)
        self.assertNotIn("apiKey", source)

    def test_tasting_lab_core_labels_are_in_glossary(self):
        source = read(TASTING_LAB)
        for label in ("甜度", "酸度", "单宁", "酒体", "余味"):
            self.assertIn(label, self.terms, label)
            self.assertIn(label, source, label)

    def test_glossary_has_english_and_alias_coverage(self):
        for t in self.data["terms"]:
            self.assertTrue(t["en"].strip(), t["id"])
        with_aliases = [t for t in self.data["terms"] if t["aliases"]]
        self.assertGreaterEqual(len(with_aliases), 10)

    def test_no_internal_ids_or_ratings_leak_into_definitions(self):
        for t in self.data["terms"]:
            definition = t["definition"]
            self.assertNotRegex(definition, r"\bsrc-[a-z0-9-]+\b", t["id"])
            self.assertNotRegex(definition, r"\d+\s*/\s*100", t["id"])
            self.assertNotIn("https://", definition, t["id"])

    def test_node_tests_cover_matching_rules(self):
        source = read(NODE_TEST)
        for token in ("boundary-safe matching", "dedupes repeated mentions", "normalization parity", "termAliases"):
            self.assertIn(token, source)


if __name__ == "__main__":
    unittest.main()
