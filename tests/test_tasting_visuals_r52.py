"""R52 acceptance tests: Tasting Lab sensory charts (real user data only)."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "apps" / "site" / "src"
LIB = SITE / "lib" / "tasting-visuals.ts"
RADAR = SITE / "components" / "tasting" / "SensoryRadar.tsx"
LAB = SITE / "components" / "TastingLab.tsx"
REFERENCE = SITE / "components" / "TastingVisualReference.astro"
DISCOVERY = SITE / "pages" / "discovery" / "index.astro"
NODE_TEST = ROOT / "apps" / "site" / "tests" / "tasting-visuals.test.ts"
DIST = ROOT / "apps" / "site" / "dist"


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


class TestTastingVisualSources(unittest.TestCase):
    def setUp(self):
        self.lib = read(LIB)
        self.radar = read(RADAR)
        self.lab = read(LAB)
        self.reference = read(REFERENCE)

    def test_files_exist(self):
        for path in (LIB, RADAR, LAB, REFERENCE, DISCOVERY, NODE_TEST):
            self.assertTrue(path.is_file(), path)

    def test_missing_dimensions_stay_null(self):
        self.assertIn("value: found ? index : null", self.lib)
        self.assertNotIn("?? 0", self.lib.split('function axis', 1)[1].split('export function buildSensoryRadar', 1)[0])
        self.assertIn("RADAR_DISCLOSURE", self.lib)
        self.assertIn("不补零", self.lib)
        self.assertIn("不是品质评分", self.lib)

    def test_runs_break_at_gaps(self):
        self.assertIn("last[last.length - 1] === i - 1", self.lib)
        self.assertIn("runs.push([i])", self.lib)

    def test_radar_component_never_fills_gaps(self):
        self.assertIn('role="img"', self.radar)
        self.assertIn("未填维度不补零", self.radar)
        self.assertIn("strokeDasharray={axis.value === null ? '3 3' : undefined}", self.radar)
        self.assertIn("radar.runs.map", self.radar)
        # Only runs become polylines; there is no all-axes polygon.
        self.assertNotRegex(self.radar, r"<polygon[^>]*points=\{radar\.axes\.map")

    def test_lab_uses_real_selected_record(self):
        self.assertIn("buildSensoryRadar", self.lab)
        self.assertIn("<SensoryRadarChart radar={radar} />", self.lab)
        self.assertIn("records.find((r) => r.id === radarId) ?? records[0] ?? null", self.lab)
        self.assertIn("未填维度不会补零", self.lab)

    def test_reference_charts_are_data_driven(self):
        for fn in ("aromaWheelSectors", "colorSwatches", "structureScales", "TASTING_FLOW"):
            self.assertIn(fn, self.reference)
        # No hand-typed vocabulary in the template.
        for label in ("果香", "花香", "单宁", "干型", "紫红"):
            self.assertNotIn(f">{label}<", self.reference, label)
        self.assertIn("色块仅为屏幕示意", self.reference)
        self.assertIn("不是品质高低", self.reference)

    def test_discovery_page_renders_reference(self):
        source = read(DISCOVERY)
        self.assertIn("<TastingVisualReference />", source)

    def test_no_network_or_model_calls(self):
        for source in (self.lib, self.radar, self.reference):
            for forbidden in ("fetch(", "XMLHttpRequest", "apiKey", "API_KEY", "openai"):
                self.assertNotIn(forbidden, source)

    def test_node_tests_cover_zero_fill_and_runs(self):
        node = read(NODE_TEST)
        for token in ("never zero-fills", "groups consecutive recorded axes", "closed run", "eight aroma sectors"):
            self.assertIn(token, node)


class TestBuiltTastingPage(unittest.TestCase):
    def test_reference_section_in_build(self):
        if not DIST.exists():
            self.skipTest("site build not present")
        html = (DIST / "discovery" / "index.html").read_text(encoding="utf-8")
        self.assertIn("品鉴视觉参考", html)
        self.assertIn("香气轮（8 类）", html)
        self.assertIn("颜色对照（7 级）", html)
        self.assertIn("结构刻度（5 条）", html)
        self.assertIn("品鉴流程（5 步）", html)
        self.assertIn("感官对照图（单条记录）", html)
        self.assertGreaterEqual(len(re.findall(r"香气轮：", html)), 1)


if __name__ == "__main__":
    unittest.main()
