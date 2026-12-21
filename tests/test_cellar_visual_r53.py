"""R53 acceptance tests: My Wine / cellar visuals."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "apps" / "site" / "src"
LIB = SITE / "lib" / "cellar-visual.ts"
VISUALS = SITE / "components" / "cellar" / "CellarVisuals.tsx"
APP = SITE / "components" / "SommelierApp.tsx"
ME = SITE / "pages" / "me" / "index.astro"
NODE_TEST = ROOT / "apps" / "site" / "tests" / "cellar-visual.test.ts"
DIST = ROOT / "apps" / "site" / "dist"


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


class TestCellarVisualSources(unittest.TestCase):
    def setUp(self):
        self.lib = read(LIB)
        self.visuals = read(VISUALS)
        self.app = read(APP)

    def test_files_exist(self):
        for path in (LIB, VISUALS, APP, ME, NODE_TEST):
            self.assertTrue(path.is_file(), path)

    def test_vintage_parsing_is_strict(self):
        self.assertIn("(1[89]\\d{2}|20\\d{2}|21\\d{2})", self.lib)
        self.assertIn("return null;", self.lib)
        self.assertNotIn("parseInt", self.lib)

    def test_status_styles_cover_recorded_statuses(self):
        for status in ("收藏", "待开", "已喝", "已送礼"):
            self.assertIn(f"{status}:", self.lib)
        self.assertIn("export const CELLAR_STATUSES", self.lib)

    def test_bottle_is_schematic_not_a_real_label(self):
        self.assertIn("CELLAR_VISUAL_NOTE", self.lib)
        self.assertIn("不是真实酒标照片", self.lib)
        self.assertIn("不识别酒款真伪", self.lib)
        self.assertIn("非真实酒标", self.visuals)
        self.assertNotIn("<img", self.visuals)

    def test_visuals_use_only_recorded_fields(self):
        self.assertIn("entry.name", self.visuals)
        self.assertIn("entry.vintage", self.visuals)
        self.assertIn("entry.status", self.visuals)
        self.assertIn("entry.detail", self.visuals)
        self.assertIn("cellarStats(entries)", self.visuals)
        # No guessed wine colour/type from the free-text detail.
        for guess in ("includes('红')", "includes('白')", "includes('起泡')"):
            self.assertNotIn(guess, self.lib)
            self.assertNotIn(guess, self.visuals)

    def test_app_keeps_storage_and_uses_components(self):
        self.assertIn("uwine:sommelier:cellar:v1", self.app)
        self.assertIn("CellarEmptyState", self.app)
        self.assertIn("CellarLabel", self.app)
        self.assertIn("CellarStatsStrip", self.app)
        self.assertIn('id="cellar-form"', self.app)

    def test_my_wine_page_has_honest_rack(self):
        page = read(ME)
        self.assertIn("本机酒窖：记录只保存在当前浏览器", page)
        self.assertIn("瓶型插图为示意", page)
        self.assertIn("<svg", page)

    def test_no_network_or_model_calls(self):
        for source in (self.lib, self.visuals):
            for forbidden in ("fetch(", "XMLHttpRequest", "localStorage", "apiKey", "API_KEY"):
                self.assertNotIn(forbidden, source)

    def test_node_tests_cover_parsing_and_stats(self):
        node = read(NODE_TEST)
        for token in ("never coerces NV", "counts only filled fields", "groups decades in order", "falls back neutrally"):
            self.assertIn(token, node)

    def test_built_my_wine_page(self):
        if not DIST.exists():
            self.skipTest("site build not present")
        html = (DIST / "me" / "index.html").read_text(encoding="utf-8")
        self.assertIn("瓶型插图为示意", html)
        self.assertIn("现在可用（本机）", html)


if __name__ == "__main__":
    unittest.main()
