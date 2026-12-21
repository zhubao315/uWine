"""R48 acceptance tests: wine history timeline visuals."""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "apps" / "site" / "src"
HISTORY_LIB = SITE / "lib" / "history.ts"
OVERVIEW = SITE / "components" / "HistoryOverview.astro"
PAGE = SITE / "pages" / "knowledge" / "history" / "index.astro"
DATA = ROOT / "data" / "seed" / "history.json"
NODE_TEST = ROOT / "apps" / "site" / "tests" / "history.test.ts"
DIST = ROOT / "apps" / "site" / "dist"


class TestHistoryVisualSources(unittest.TestCase):
    def setUp(self):
        self.lib = HISTORY_LIB.read_text(encoding="utf-8")
        self.overview = OVERVIEW.read_text(encoding="utf-8")
        self.page = PAGE.read_text(encoding="utf-8")
        self.events = json.loads(DATA.read_text(encoding="utf-8"))["events"]

    def test_files_exist(self):
        for path in (HISTORY_LIB, OVERVIEW, PAGE, DATA, NODE_TEST):
            self.assertTrue(path.is_file(), path)

    def test_eras_are_defined_and_data_driven(self):
        self.assertIn("export const ERAS", self.lib)
        self.assertEqual(self.lib.count("{ id: '"), 5)
        self.assertIn("year >= e.from && year < e.to", self.lib)
        # Counts are accumulated from the events, not hard-coded.
        self.assertIn("bucket[scope].push(event)", self.lib)
        self.assertNotIn("world: 10", self.lib)
        self.assertNotIn("china: 7", self.lib)

    def test_every_evidence_type_has_a_shape(self):
        types = {e["evidence_type"] for e in self.events}
        for evidence in types:
            self.assertIn(evidence, self.lib)
        for shape in ("●", "■", "▲", "◆"):
            self.assertIn(shape, self.lib)
        # The overview renders the shapes from the same metadata, not copies.
        self.assertIn("EVIDENCE_META[type].shape", self.overview)

    def test_overview_is_accessible_and_shape_first(self):
        self.assertIn('aria-labelledby="history-overview-heading"', self.overview)
        self.assertIn("aria-label=", self.overview)
        self.assertIn("不只靠颜色", self.overview)
        self.assertIn("evidenceSegments", self.overview)
        self.assertIn("evidenceSummary", self.overview)
        self.assertNotIn("<img", self.overview)

    def test_page_groups_events_by_era_with_anchors(self):
        self.assertIn("buildHistoryOverview", self.page)
        self.assertIn("<HistoryOverview", self.page)
        self.assertIn("id={`era-${sec.scope}-${era.id}`}", self.page)
        self.assertIn("eraRangeLabel(era)", self.page)

    def test_no_fabricated_historical_imagery(self):
        self.assertNotIn("<img", self.page)
        for forbidden in ("AI 复原图", "历史照片", "文物照片"):
            self.assertNotIn(forbidden, self.page)

    def test_built_page_has_nine_populated_era_sections(self):
        if not DIST.exists():
            self.skipTest("site build not present")
        html = (DIST / "knowledge" / "history" / "index.html").read_text(encoding="utf-8")
        self.assertEqual(len(re.findall(r'id="era-(world|china)-', html)), 9)
        self.assertEqual(len(re.findall(r'href="#era-(world|china)-', html)), 9)
        self.assertIn("17 条事件", html)
        for shape in ("●", "■", "▲", "◆"):
            self.assertIn(shape, html)

    def test_node_tests_cover_boundaries_and_conservation(self):
        node = NODE_TEST.read_text(encoding="utf-8")
        for token in ("half-open ranges", "keeps every event", "evidence counts sum", "sum to 100"):
            self.assertIn(token, node)


if __name__ == "__main__":
    unittest.main()
