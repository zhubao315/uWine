"""R56 acceptance tests: responsive images, WebP variants and lazy loading."""
import importlib.util
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "apps" / "site" / "src"
VARIANTS = ROOT / "data" / "seed" / "image-variants.json"
RESPONSIVE = SITE / "components" / "images" / "ResponsiveImage.astro"
HOME = SITE / "pages" / "index.astro"
GRAPE_PAGE = SITE / "pages" / "knowledge" / "grapes" / "[id].astro"
EXPLORER = SITE / "components" / "GrapeExplorer.tsx"
DIST = ROOT / "apps" / "site" / "dist"


def load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


iv = load(ROOT / "scripts" / "image_variants.py", "image_variants")


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


class TestVariantManifest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(VARIANTS.read_text(encoding="utf-8"))

    def test_manifest_shape(self):
        self.assertEqual(self.data["meta"]["version"], 1)
        self.assertIn("variants", self.data)
        self.assertIn("fallback_only", self.data)

    def test_every_variant_is_valid_and_smaller(self):
        self.assertEqual(iv.check(self.data), [])
        for source, entries in self.data["variants"].items():
            src = ROOT / "apps" / "site" / "public" / source.lstrip("/")
            for entry in entries:
                out = ROOT / "apps" / "site" / "public" / entry["file"].lstrip("/")
                self.assertTrue(out.is_file(), entry["file"])
                self.assertLess(out.stat().st_size, src.stat().st_size, entry["file"])
                info = iv.webp_info(out)
                self.assertIsNotNone(info, entry["file"])
                self.assertEqual(info[0], entry["width"])

    def test_fallback_entries_have_reasons(self):
        # A source can have some widths and still fall back for others (the hero
        # keeps 480w WebP but its 960w WebP was not smaller than the JPEG).
        for source, reason in self.data["fallback_only"].items():
            self.assertTrue(reason.strip(), source)

    def test_hero_has_a_mobile_variant(self):
        hero = self.data["variants"]["/images/hero/saint-emilion.jpg"]
        self.assertTrue(any(v["width"] <= 480 for v in hero))

    def test_no_variant_upscales(self):
        ia = load(ROOT / "scripts" / "image_audit.py", "image_audit")
        for source, entries in self.data["variants"].items():
            src = ROOT / "apps" / "site" / "public" / source.lstrip("/")
            # Source dimensions come from the audit parser (JPEG/PNG headers).
            src_width = ia.image_info(src)["width"]
            for entry in entries:
                self.assertLessEqual(entry["width"], src_width, entry["file"])


class TestResponsiveMarkup(unittest.TestCase):
    def test_component_keeps_fallback_and_dimensions(self):
        source = read(RESPONSIVE)
        self.assertIn("<picture>", source)
        self.assertIn('type="image/webp"', source)
        self.assertIn('type="image/jpeg"', source)
        self.assertIn("srcset={webpSrcset}", source)
        self.assertIn("width={intrinsicWidth}", source)
        self.assertIn("height={intrinsicHeight}", source)
        self.assertIn('decoding="async"', source)
        self.assertIn("getImageVariants", source)

    def test_home_hero_uses_responsive_image(self):
        home = read(HOME)
        self.assertIn("import ResponsiveImage", home)
        self.assertIn('src="/images/hero/saint-emilion.jpg"', home)
        self.assertIn('sizes="100vw"', home)
        self.assertIn("fetchpriority=\"high\"", home)
        self.assertIn("ariaHidden", home)
        self.assertIn("width={960}", home)
        self.assertIn("height={513}", home)
        self.assertNotIn("HERO_SRC", home)

    def test_grape_detail_uses_responsive_image(self):
        page = read(GRAPE_PAGE)
        self.assertIn("import ResponsiveImage", page)
        self.assertGreaterEqual(page.count("<ResponsiveImage"), 2)
        self.assertIn('sizes="(min-width: 768px) 33vw, 100vw"', page)

    def test_explorer_cards_have_dimensions_and_webp(self):
        source = read(EXPLORER)
        self.assertIn("img.webp_url", source)
        self.assertIn("width={img.width}", source)
        self.assertIn("height={img.height}", source)
        self.assertIn('decoding="async"', source)


class TestBuiltOutput(unittest.TestCase):
    def setUp(self):
        if not DIST.exists():
            self.skipTest("site build not present")

    def test_hero_picture(self):
        html = (DIST / "index.html").read_text(encoding="utf-8")
        self.assertIn("<picture>", html)
        self.assertIn('type="image/webp"', html)
        self.assertIn('type="image/jpeg"', html)
        self.assertIn("fetchpriority=\"high\"", html)
        self.assertIn('width="960"', html)
        self.assertIn('height="513"', html)

    def test_grape_detail_pictures(self):
        html = (DIST / "knowledge" / "grapes" / "cabernet-sauvignon" / "index.html").read_text(encoding="utf-8")
        self.assertGreaterEqual(html.count("<picture>"), 2)
        self.assertIn("image/webp", html)

    def test_card_uses_webp(self):
        html = (DIST / "knowledge" / "grapes" / "index.html").read_text(encoding="utf-8")
        self.assertIn("riesling-cluster-700w.webp", html)
        self.assertRegex(html, r'<img[^>]*width="700"[^>]*height="467"')


if __name__ == "__main__":
    unittest.main()
