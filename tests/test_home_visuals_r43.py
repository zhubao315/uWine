"""R43 acceptance tests: homepage visual identity (module glyphs)."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "apps" / "site" / "src"
GLYPH = SITE / "components" / "ModuleGlyph.astro"
VISUALS = SITE / "lib" / "visuals.ts"
HOME = SITE / "pages" / "index.astro"
DIST_HOME = ROOT / "apps" / "site" / "dist" / "index.html"

KINDS = ["knowledge", "explore", "intelligence", "sommelier", "tasting", "cellar", "network"]


class TestModuleGlyph(unittest.TestCase):
    def setUp(self):
        self.glyph = GLYPH.read_text(encoding="utf-8")
        self.visuals = VISUALS.read_text(encoding="utf-8")
        self.home = HOME.read_text(encoding="utf-8")

    def test_kinds_are_shared_not_exported_from_astro(self):
        for kind in KINDS:
            self.assertIn(f"'{kind}'", self.visuals)
        self.assertIn("import type { GlyphKind } from '../lib/visuals';", self.glyph)
        self.assertNotIn("export type", self.glyph)

    def test_one_branch_per_kind(self):
        branches = re.findall(r"kind === '([a-z]+)'", self.glyph)
        self.assertEqual(sorted(branches), sorted(KINDS))

    def test_decorative_and_accessible(self):
        self.assertIn('aria-hidden="true"', self.glyph)
        self.assertIn('focusable="false"', self.glyph)
        self.assertIn('data-module-glyph={kind}', self.glyph)

    def test_line_art_only_no_raster_or_external_assets(self):
        self.assertNotIn("<img", self.glyph)
        self.assertNotIn("<image", self.glyph)
        self.assertNotIn("http", self.glyph.lower())
        self.assertIn("stroke=\"currentColor\"", self.glyph)
        self.assertNotRegex(self.glyph, r"#[0-9a-fA-F]{3,6}\b")

    def test_home_uses_glyphs_for_tasks_and_loop(self):
        self.assertIn("import ModuleGlyph from '../components/ModuleGlyph.astro';", self.home)
        self.assertIn("import type { GlyphKind } from '../lib/visuals';", self.home)
        task_icons = re.findall(r"icon: '([a-z]+)'", self.home)
        # six task entries + four loop steps
        self.assertEqual(len(task_icons), 10, task_icons)
        self.assertEqual(set(task_icons), set(KINDS))
        self.assertIn("<ModuleGlyph kind={t.icon}", self.home)
        self.assertIn("<ModuleGlyph kind={step.icon}", self.home)

    def test_hero_photo_stays_decorative_with_real_credit(self):
        self.assertIn('alt=""', self.home)
        self.assertIn('aria-hidden="true"', self.home)
        self.assertIn("fetchpriority=\"high\"", self.home)
        self.assertIn("heroImg.license", self.home)
        self.assertIn("heroImg.credit", self.home)

    def test_no_fabricated_visual_claims(self):
        for forbidden in ("AI 生成", "示意图冒充", "真实照片为准"):
            self.assertNotIn(forbidden, self.glyph + self.home)

    def test_built_homepage_contains_ten_glyphs(self):
        if not DIST_HOME.exists():
            self.skipTest("site build not present")
        html = DIST_HOME.read_text(encoding="utf-8")
        self.assertEqual(len(re.findall(r'data-module-glyph="', html)), 10)
        for kind in KINDS:
            self.assertIn(f'data-module-glyph="{kind}"', html)


if __name__ == "__main__":
    unittest.main()
