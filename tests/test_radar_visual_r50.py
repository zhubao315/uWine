"""R50 acceptance tests: Radar visual components (real-count digest, shape-coded
source types, no fabricated trend charts)."""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "apps" / "site" / "src"
RADAR_LIB = SITE / "lib" / "radar.ts"
EXPLORER = SITE / "components" / "RadarExplorer.tsx"
DATA_TS = SITE / "lib" / "data.ts"
LATEST = ROOT / "data" / "intelligence" / "latest.json"
NODE_TEST = ROOT / "apps" / "site" / "tests" / "radar.test.ts"
DIST = ROOT / "apps" / "site" / "dist"


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


class TestRadarVisualSources(unittest.TestCase):
    def setUp(self):
        self.lib = read(RADAR_LIB)
        self.explorer = read(EXPLORER)
        self.data_ts = read(DATA_TS)

    def test_digest_is_real_counts_only(self):
        self.assertIn("export function dailyCounts", self.lib)
        self.assertIn("export function radarDigest", self.lib)
        self.assertIn("total: items.length", self.lib)
        self.assertIn("span: days.length", self.lib)
        # No trend/score/forecast field in the digest.
        digest = self.lib.split("export function radarDigest", 1)[1].split("export function", 1)[0]
        for forbidden in ("trend", "score", "forecast", "sentiment", "momentum"):
            self.assertNotIn(f"{forbidden}:", digest)

    def test_every_registry_source_type_has_a_shape(self):
        labels = set(re.findall(r"[a-z_]+: '([^']+)'", self.data_ts.split("RADAR_SOURCE_TYPE_LABELS", 1)[1].split("}", 1)[0]))
        self.assertGreaterEqual(len(labels), 6)
        for label in labels:
            self.assertIn(f"{label}: {{ shape:", self.lib, label)
        self.assertIn("其他来源: { shape: '·'", self.lib)

    def test_explorer_renders_labelled_bars_and_badges(self):
        self.assertIn("radarDigest", self.explorer)
        self.assertIn("data-radar-digest", self.explorer)
        self.assertIn('role="img"', self.explorer)
        self.assertIn("每日采集条数", self.explorer)
        self.assertIn("不是趋势判断、热度或重要性评分", self.explorer)
        self.assertIn("sourceTypeStyle", self.explorer)
        self.assertIn("aria-label={`来源类型：", self.explorer)

    def test_no_fake_market_or_price_chart(self):
        self.assertIn("无可靠数据时不绘制市场/价格趋势", self.explorer)
        self.assertIn("「市场」维度没有结构化数据", self.explorer)

    def test_node_tests_cover_digest(self):
        node = read(NODE_TEST)
        for token in ("counts items per real day", "no trend or score field", "groups source types", "shapes, with a neutral fallback"):
            self.assertIn(token, node)

    def test_built_page(self):
        if not DIST.exists():
            self.skipTest("site build not present")
        html = (DIST / "radar" / "index.html").read_text(encoding="utf-8")
        items = json.loads(LATEST.read_text(encoding="utf-8"))["items"]
        days = len({(i.get("published_at") or i.get("captured_at") or "")[:10] for i in items} - {""})
        self.assertIn("data-radar-digest", html)
        self.assertEqual(len(re.findall(r'class="flex min-w-0 flex-1 flex-col items-center gap-1"', html)), days)
        self.assertEqual(len(re.findall(r'aria-label="来源类型：', html)), len(items))
        self.assertIn("不是趋势判断", html)


if __name__ == "__main__":
    unittest.main()
