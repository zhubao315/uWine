"""R44 acceptance tests: original knowledge panorama SVG on /knowledge/."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "apps" / "site" / "src"
MAP = SITE / "components" / "KnowledgeMap.astro"
PAGE = SITE / "pages" / "knowledge" / "index.astro"
DIST = ROOT / "apps" / "site" / "dist"


class TestKnowledgeMap(unittest.TestCase):
    def setUp(self):
        self.map = MAP.read_text(encoding="utf-8")
        self.page = PAGE.read_text(encoding="utf-8")

    def test_accessible_svg(self):
        self.assertIn('role="img"', self.map)
        self.assertIn('aria-labelledby="kmap-title kmap-desc"', self.map)
        self.assertIn('<title id="kmap-title">', self.map)
        self.assertIn('<desc id="kmap-desc">', self.map)
        self.assertIn("viewBox=\"0 0 760 470\"", self.map)

    def test_four_branches_and_sixteen_leaves(self):
        for branch in ("自然条件", "人类生产", "葡萄酒世界", "饮用体验"):
            self.assertIn(branch, self.map)
        hrefs = re.findall(r"href: '([^']+)'", self.map)
        self.assertEqual(len(hrefs), 16, hrefs)
        # Several concepts legitimately route to the same module hub (e.g.
        # 气候/土壤/地形 → 栽培与风土) rather than inventing thin pages.
        self.assertGreaterEqual(len(set(hrefs)), 8)

    def test_every_leaf_is_an_internal_route(self):
        for href in re.findall(r"href: '([^']+)'", self.map):
            self.assertFalse(href.startswith("/"), href)
            self.assertNotIn("http", href)
            if DIST.exists():
                self.assertTrue((DIST / href / "index.html").exists(), f"missing built target: {href}")

    def test_original_line_art_no_external_or_raster_assets(self):
        self.assertNotIn("<img", self.map)
        self.assertNotIn("<image", self.map)
        self.assertNotIn("http", self.map.replace("http://www.w3.org", ""))
        self.assertNotRegex(self.map, r"#[0-9a-fA-F]{3,6}\b")

    def test_focus_style_uses_token(self):
        self.assertIn(":focus-visible", self.map)
        self.assertIn("rgb(var(--c-focus))", self.map)

    def test_page_renders_map(self):
        self.assertIn("import KnowledgeMap from '../../components/KnowledgeMap.astro';", self.page)
        self.assertIn("<KnowledgeMap />", self.page)
        self.assertIn("panorama-heading", self.page)

    def test_honest_scope_note(self):
        self.assertIn("不是数据统计图", self.map)
        self.assertIn("节点均链接站内真实页面", self.map)

    def test_built_page_has_sixteen_svg_links(self):
        if not DIST.exists():
            self.skipTest("site build not present")
        html = (DIST / "knowledge" / "index.html").read_text(encoding="utf-8")
        self.assertIn("葡萄酒知识全景图", html)
        self.assertEqual(len(re.findall(r'class="kmap-link"', html)), 16)


if __name__ == "__main__":
    unittest.main()
