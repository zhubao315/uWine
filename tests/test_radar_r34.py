"""R34 acceptance tests: Radar page experience.

Behavioural coverage of filtering/grouping lives in
apps/site/tests/radar.test.ts; these are source contracts for the island,
accessibility and honesty rules.
"""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "apps" / "site" / "src"
RADAR_PAGE = SITE / "pages" / "radar" / "index.astro"
EXPLORER = SITE / "components" / "RadarExplorer.tsx"
RADAR_LIB = SITE / "lib" / "radar.ts"
NODE_TEST = ROOT / "apps" / "site" / "tests" / "radar.test.ts"


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


class TestRadarExplorer(unittest.TestCase):
    def setUp(self):
        self.explorer = read(EXPLORER)
        self.lib = read(RADAR_LIB)
        self.page = read(RADAR_PAGE)

    def test_files_exist(self):
        for path in (RADAR_PAGE, EXPLORER, RADAR_LIB, NODE_TEST):
            self.assertTrue(path.is_file(), path)

    def test_page_mounts_island_with_stored_fields(self):
        self.assertIn("import RadarExplorer from '../../components/RadarExplorer';", self.page)
        self.assertIn("<RadarExplorer items={radarItems} base={base} client:load />", self.page)
        self.assertIn("summary: it.summary_zh || it.summary_excerpt || ''", self.page)
        self.assertIn("tier: it.tier", self.page)
        self.assertIn("status: it.status", self.page)

    def test_explorer_reuses_shared_logic(self):
        self.assertIn("from '../lib/radar'", self.explorer)
        for fn in ("filterRadarItems", "groupRadarItems", "entityOptions", "sourceOptions", "radarStats", "isFocusItem"):
            self.assertIn(fn, self.explorer)

    def test_three_group_modes_and_no_fake_market_group(self):
        self.assertIn("timeline: '时间线'", self.explorer)
        self.assertIn("entity: '关联实体'", self.explorer)
        self.assertIn("source: '来源'", self.explorer)
        self.assertIn("「市场」维度没有结构化数据", self.explorer)

    def test_keyboard_and_aria_contracts(self):
        self.assertIn('role="group"', self.explorer)
        self.assertIn('aria-label="分组方式"', self.explorer)
        self.assertIn("aria-pressed={mode === m}", self.explorer)
        self.assertIn('role="status"', self.explorer)
        self.assertIn("aria-live=\"polite\"", self.explorer)
        # Native controls only: no clickable divs standing in for buttons.
        self.assertNotIn("onClick", self.lib)
        self.assertIn("<button", self.explorer)
        self.assertIn("<select", self.explorer)
        self.assertIn('type="search"', self.explorer)

    def test_importance_is_not_invented(self):
        self.assertIn("FOCUS_DEFINITION", self.lib)
        self.assertIn("不代表重要性、品质或可信度评级", self.lib)
        # Tier/status are displayed verbatim, never re-scored.
        self.assertIn("{item.tier}", self.explorer)
        self.assertNotIn("function score", self.lib)

    def test_no_network_storage_or_model_calls(self):
        for source in (self.explorer, self.lib):
            for forbidden in ("fetch(", "XMLHttpRequest", "localStorage", "openai", "apiKey", "API_KEY"):
                self.assertNotIn(forbidden, source)

    def test_empty_state_and_reset(self):
        self.assertIn("没有符合当前筛选的情报条目", self.explorer)
        self.assertIn("清除筛选", self.explorer)

    def test_no_sub_aa_text_opacity(self):
        import re

        for value in re.findall(r"text-ink/(\d+)", self.explorer):
            self.assertGreaterEqual(int(value), 72, f"text-ink/{value} below AA floor")

    def test_node_tests_cover_grouping_and_filters(self):
        node = read(NODE_TEST)
        for token in ("groups by day descending", "several entities", "filters by entity and source", "never mutates input", "focus requires both"):
            self.assertIn(token, node)


if __name__ == "__main__":
    unittest.main()
