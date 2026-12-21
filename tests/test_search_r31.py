"""R31 acceptance tests: global search + cross-module related entities.

Search behaviour is unit-tested in apps/site/tests/search.test.ts and
related.ts in apps/site/tests/related.test.ts; these are source contracts plus
index-coverage checks.
"""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "apps" / "site" / "src"
INDEX = SITE / "pages" / "search-index.json.ts"
SEARCH_LIB = SITE / "lib" / "search.ts"
SEARCH_UI = SITE / "components" / "SiteSearch.astro"
RELATED_LIB = SITE / "lib" / "related.ts"
RELATED_UI = SITE / "components" / "RelatedEntities.astro"
ATLAS = SITE / "pages" / "atlas" / "[id].astro"
GRAPE = SITE / "pages" / "knowledge" / "grapes" / "[id].astro"
SEARCH_TEST = ROOT / "apps" / "site" / "tests" / "search.test.ts"
RELATED_TEST = ROOT / "apps" / "site" / "tests" / "related.test.ts"


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


class TestSearchIndex(unittest.TestCase):
    def setUp(self):
        self.index = read(INDEX)

    def test_files_exist(self):
        for path in (INDEX, SEARCH_LIB, SEARCH_UI, RELATED_LIB, RELATED_UI, ATLAS, GRAPE, SEARCH_TEST, RELATED_TEST):
            self.assertTrue(path.is_file(), path)

    def test_index_covers_every_searchable_module(self):
        for getter in (
            "getRegions",
            "getWineries",
            "getVariables",
            "getIntelItemsAll",
            "getGrapes",
            "getKnowledgeArticles",
            "getLibraryItems",
        ):
            self.assertIn(getter, self.index)
        for type_label in ("页面", "产区", "酒庄", "变量", "新闻", "葡萄品种", "知识", "资料库", "工具"):
            self.assertIn(type_label, self.index)

    def test_hay_is_normalized_with_the_shared_function(self):
        self.assertIn("import { normalizeSearchText } from '../lib/search';", self.index)
        hay_lines = re.findall(r"hay: normalizeSearchText\(\[(.*?)\]", self.index, re.S)
        self.assertGreaterEqual(len(hay_lines), 9)
        self.assertNotIn("].join(' ').toLowerCase()", self.index)

    def test_aliases_and_english_terms_are_indexed(self):
        for token in ("g.en", "g.synonyms", "e.name.en", "e.name.aliases", "w.name.en", "w.name.aliases", "v.en", "a.title_en"):
            self.assertIn(token, self.index)

    def test_knowledge_urls_have_trailing_slash(self):
        self.assertIn("knowledge/${a.id.toLowerCase()}/", self.index)
        self.assertNotRegex(self.index, r"knowledge/\$\{a\.id\.toLowerCase\(\)\}`")


class TestSearchUi(unittest.TestCase):
    def setUp(self):
        self.ui = read(SEARCH_UI)

    def test_ui_reuses_the_shared_matcher(self):
        self.assertIn("from '../lib/search'", self.ui)
        for fn in ("matchEntries", "groupByType", "emptyStateSuggestions", "MAX_RESULTS"):
            self.assertIn(fn, self.ui)
        self.assertNotIn("hay.includes(", self.ui)

    def test_empty_state_offers_real_suggestions(self):
        self.assertIn("data-search-suggestions", self.ui)
        self.assertIn("试试这些真实条目", self.ui)
        # Chips come from the loaded index, never a hardcoded fake term.
        self.assertIn("emptyStateSuggestions(index, 6)", self.ui)

    def test_result_count_and_limit_are_announced(self):
        self.assertIn("data-search-count", self.ui)
        self.assertIn("role=\"status\"", self.ui)
        self.assertIn("shown = matches.slice(0, MAX_RESULTS)", self.ui)

    def test_deep_link_still_supported(self):
        self.assertIn("URLSearchParams(window.location.search).get('q')", self.ui)


class TestRelatedEntities(unittest.TestCase):
    def setUp(self):
        self.lib = read(RELATED_LIB)

    def test_exact_id_matching_only(self):
        self.assertIn("(x.typical_regions ?? []).includes(id)", self.lib)
        self.assertIn("(x.parent_ids ?? []).includes(id)", self.lib)
        self.assertIn("r.type === type && r.id === target", self.lib)
        self.assertIn("intelEntityIds.has(e.id)", self.lib)
        self.assertNotIn("includes(id.toLowerCase", self.lib)

    def test_links_are_real_routes(self):
        self.assertIn("atlas/country/${region.id}/", self.lib)
        self.assertIn("atlas/${region.id}/", self.lib)
        self.assertIn("knowledge/${a.id.toLowerCase()}/", self.lib)
        self.assertIn("radar/news/${it.item_id}/", self.lib)

    def test_component_wired_into_entity_pages(self):
        for page in (ATLAS, GRAPE):
            source = read(page)
            self.assertIn("RelatedEntities", source)
            self.assertIn("buildRelatedEntities", source)
        self.assertIn("aria-labelledby", read(RELATED_UI))

    def test_no_network_or_model_calls(self):
        for source in (self.lib, read(RELATED_UI), read(SEARCH_LIB)):
            for forbidden in ("fetch(", "XMLHttpRequest", "openai", "apiKey", "API_KEY"):
                self.assertNotIn(forbidden, source)

    def test_node_tests_cover_ranking_and_groups(self):
        search = read(SEARCH_TEST)
        for token in ("diacritic", "any order", "exact title", "groups by type", "real entries"):
            self.assertIn(token, search)
        related = read(RELATED_TEST)
        for token in ("parent region", "caps each group", "country route", "unrelated intel"):
            self.assertIn(token, related)


if __name__ == "__main__":
    unittest.main()
