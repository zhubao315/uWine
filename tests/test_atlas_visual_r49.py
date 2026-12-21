"""R49 acceptance tests: Atlas visual archive (photo or honest placeholder,
terroir glyphs, photo coverage on the Atlas index)."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "apps" / "site" / "src"
LIB = SITE / "lib" / "atlas-visual.ts"
PHOTO = SITE / "components" / "AtlasPhoto.astro"
GLYPH = SITE / "components" / "TerroirGlyph.astro"
DETAIL = SITE / "pages" / "atlas" / "[id].astro"
INDEX = SITE / "pages" / "atlas" / "index.astro"
DIST = ROOT / "apps" / "site" / "dist"


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


class TestAtlasVisualSources(unittest.TestCase):
    def setUp(self):
        self.photo = read(PHOTO)
        self.glyph = read(GLYPH)
        self.detail = read(DETAIL)
        self.index = read(INDEX)

    def test_files_exist(self):
        for path in (LIB, PHOTO, GLYPH, DETAIL, INDEX):
            self.assertTrue(path.is_file(), path)

    def test_photo_component_has_two_honest_branches(self):
        self.assertIn('data-atlas-photo="registered"', self.photo)
        self.assertIn('data-atlas-photo="placeholder"', self.photo)
        self.assertIn("真实摄影（并非示意生成图）", self.photo)
        self.assertIn("暂无授权图片", self.photo)
        self.assertIn("不以生成图、通用葡萄园图或其它产区照片代替", self.photo)
        self.assertIn("image.license", self.photo)
        self.assertIn("image.credit", self.photo)

    def test_placeholder_never_renders_an_image(self):
        placeholder = self.photo.split('data-atlas-photo="placeholder"', 1)[1]
        self.assertNotIn("<img", placeholder)
        self.assertIn("<svg", placeholder)

    def test_photo_alt_is_not_called_a_schematic(self):
        self.assertNotIn("示意图`", self.photo)
        self.assertIn("实景照片", self.photo)

    def test_terroir_glyphs_cover_four_dimensions(self):
        for kind in ("climate", "soil", "terrain", "human"):
            self.assertIn(f"kind === '{kind}'", self.glyph)
        self.assertIn('aria-hidden="true"', self.glyph)
        self.assertNotIn("<img", self.glyph)

    def test_detail_page_uses_components(self):
        self.assertIn("import AtlasPhoto from '../../components/AtlasPhoto.astro';", self.detail)
        self.assertIn("import TerroirGlyph from '../../components/TerroirGlyph.astro';", self.detail)
        self.assertIn("<AtlasPhoto", self.detail)
        self.assertIn("<TerroirGlyph kind={row.key} />", self.detail)
        # The old inline figure with the misleading alt is gone.
        self.assertNotIn("示意图`}", self.detail)

    def test_winery_placeholder_links_to_parent_region(self):
        self.assertIn("entity.entity_type === 'winery' && parentEntity", self.detail)
        self.assertIn("parentHref={parentHref}", self.detail)
        self.assertIn("parentLabel={parentLabel}", self.detail)

    def test_index_reports_photo_coverage(self):
        self.assertIn("atlasPhotoCoverage", self.index)
        self.assertIn("图片档案覆盖", self.index)
        self.assertIn("photoCoverage.regions.withPhoto", self.index)
        self.assertIn("photoCoverage.wineries.withPhoto", self.index)


class TestBuiltAtlasPages(unittest.TestCase):
    def setUp(self):
        if not DIST.exists():
            self.skipTest("site build not present")

    def test_region_with_registered_photo(self):
        html = (DIST / "atlas" / "region-bordeaux" / "index.html").read_text(encoding="utf-8")
        self.assertEqual(len(re.findall(r'data-atlas-photo="registered"', html)), 1)
        self.assertEqual(len(re.findall(r'data-atlas-photo="placeholder"', html)), 0)
        self.assertIn("实景照片", html)
        self.assertIn("CC BY", html)

    def test_winery_without_photo_gets_placeholder_and_parent_link(self):
        html = (DIST / "atlas" / "winery-el-esteco" / "index.html").read_text(encoding="utf-8")
        self.assertEqual(len(re.findall(r'data-atlas-photo="placeholder"', html)), 1)
        self.assertEqual(len(re.findall(r'data-atlas-photo="registered"', html)), 0)
        self.assertIn("暂无授权图片", html)
        self.assertIn("查看母产区", html)

    def test_every_terroir_card_has_a_glyph(self):
        html = (DIST / "atlas" / "region-bordeaux" / "index.html").read_text(encoding="utf-8")
        cards = re.findall(r"data-terroir-field=\"([a-z]+)\"", html)
        self.assertEqual(len(cards), 4)
        for key in cards:
            card = html.split(f'data-terroir-field="{key}"', 1)[1][:600]
            self.assertIn("<svg", card, key)

    def test_index_shows_real_coverage(self):
        html = (DIST / "atlas" / "index.html").read_text(encoding="utf-8")
        self.assertIn("图片档案覆盖", html)
        self.assertIn("253 / 385", html)
        self.assertIn("235 / 254", html)
        self.assertIn("18 / 105", html)


if __name__ == "__main__":
    unittest.main()
