"""R51 acceptance tests: AI Sommelier visual system (glyphs, serving gauge,
static serving reference)."""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "apps" / "site" / "src"
GLYPH = SITE / "components" / "sommelier" / "SommelierGlyph.tsx"
GAUGE = SITE / "components" / "sommelier" / "ServingGauge.tsx"
APP = SITE / "components" / "SommelierApp.tsx"
PAGE = SITE / "pages" / "sommelier" / "index.astro"
ADVICE = ROOT / "data" / "seed" / "sommelier-advice.json"
DIST = ROOT / "apps" / "site" / "dist"


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


class TestSommelierVisualSources(unittest.TestCase):
    def setUp(self):
        self.glyph = read(GLYPH)
        self.gauge = read(GAUGE)
        self.app = read(APP)
        self.page = read(PAGE)
        self.advice = json.loads(ADVICE.read_text(encoding="utf-8"))

    def test_files_exist(self):
        for path in (GLYPH, GAUGE, APP, PAGE, ADVICE):
            self.assertTrue(path.is_file(), path)

    def test_glyphs_cover_every_capability(self):
        for cap in self.advice["capabilities"]:
            glyph = re.search(rf"if \(id\.startsWith\('{cap['id'].split('-')[0]}'\)\) return '([a-z]+)'", self.glyph)
            if cap["id"].startswith("cellar") or cap["id"].startswith("model"):
                continue
            self.assertIsNotNone(glyph, cap["id"])
        for kind in ("recommend", "pairing", "service", "poetry", "cellar", "model"):
            self.assertIn(f"{kind}: (", self.glyph)

    def test_glyphs_are_decorative_line_art(self):
        self.assertIn('aria-hidden="true"', self.glyph)
        self.assertIn("focusable=\"false\"", self.glyph)
        self.assertIn("stroke=\"currentColor\"", self.glyph)
        self.assertNotIn("<img", self.glyph)
        self.assertNotRegex(self.glyph, r"#[0-9a-fA-F]{3,6}\b")

    def test_gauge_is_labelled_and_range_only(self):
        self.assertIn('role="img"', self.gauge)
        self.assertIn("aria-label={label}", self.gauge)
        self.assertIn("风格级建议侍酒温度", self.gauge)
        self.assertIn("const SCALE_MIN = 4;", self.gauge)
        self.assertIn("const SCALE_MAX = 22;", self.gauge)
        self.assertIn("非瓶酒实测", self.gauge)
        # No fetch or invented measurement.
        for forbidden in ("fetch(", "XMLHttpRequest", "apiKey", "measured"):
            self.assertNotIn(forbidden, self.gauge)

    def test_app_wires_glyph_and_gauge(self):
        self.assertIn("from './sommelier/SommelierGlyph'", self.app)
        self.assertIn("from './sommelier/ServingGauge'", self.app)
        self.assertIn("<SommelierGlyph kind={capabilityGlyph(cap.id)}", self.app)
        self.assertIn("<ServingGauge", self.app)
        self.assertIn("tempMin: code.t[0]", self.app)
        self.assertIn("tempMax: code.t[1]", self.app)

    def test_page_reference_is_derived_not_hardcoded(self):
        self.assertIn("advice.serving_text.glass", self.page)
        self.assertIn("advice.serving_text.decant", self.page)
        self.assertIn("servingCodes.map((c) => c.t[0])", self.page)
        self.assertIn("servingCodes.map((c) => c.t[1])", self.page)
        # Real glass names must come from the payload, not be typed into the page.
        for name in ("波尔多杯", "勃艮第杯", "郁金香"):
            self.assertNotIn(name, self.page, name)
        self.assertIn("没有实物图片时不放示意图冒充真实杯具", self.page)

    def test_reference_counts_match_the_payload(self):
        self.assertEqual(len(self.advice["serving_text"]["glass"]), 8)
        self.assertEqual(len(self.advice["serving_text"]["decant"]), 5)

    def test_built_page(self):
        if not DIST.exists():
            self.skipTest("site build not present")
        html = (DIST / "sommelier" / "index.html").read_text(encoding="utf-8")
        self.assertIn("侍酒视觉参考", html)
        self.assertIn("侍酒温度刻度", html)
        self.assertIn("杯型对照（8）", html)
        self.assertIn("醒酒 / 换瓶路径（5）", html)
        self.assertEqual(html.count("border-l-2 border-sun pl-3"), 13)


if __name__ == "__main__":
    unittest.main()
