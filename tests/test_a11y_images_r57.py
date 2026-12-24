"""R57 acceptance tests: image accessibility (alt and SVG names)."""
import importlib.util
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "apps" / "site" / "src"
AUDIT = ROOT / "scripts" / "a11y_image_audit.py"
REPORT = ROOT / "docs" / "visual" / "ALT_AUDIT.md"
RESPONSIVE = SITE / "components" / "images" / "ResponsiveImage.astro"
ATLAS_PHOTO = SITE / "components" / "AtlasPhoto.astro"
GRAPE_PAGE = SITE / "pages" / "knowledge" / "grapes" / "[id].astro"
CI = ROOT / ".github" / "workflows" / "ci.yml"
DIST = ROOT / "apps" / "site" / "dist"

spec = importlib.util.spec_from_file_location("a11y_image_audit", AUDIT)
a11y = importlib.util.module_from_spec(spec)
spec.loader.exec_module(a11y)


def audit_html(html: str) -> list[str]:
    with tempfile.TemporaryDirectory() as tmp:
        page = Path(tmp) / "page.html"
        page.write_text(html, encoding="utf-8")
        return a11y.audit_file(page)


class TestAuditorMechanics(unittest.TestCase):
    def test_missing_alt(self):
        self.assertTrue(any("without alt" in i for i in audit_html('<img src="a.jpg">')))

    def test_empty_alt_requires_explicit_decoration(self):
        self.assertTrue(any("empty alt" in i for i in audit_html('<img src="a.jpg" alt="">')))
        self.assertEqual(audit_html('<img src="a.jpg" alt="" aria-hidden="true">'), [])
        self.assertEqual(audit_html('<img src="a.jpg" alt="" role="presentation">'), [])

    def test_generic_filename_and_single_char_alts(self):
        for alt in ("image", "图片", "photo"):
            self.assertTrue(any("generic alt" in i for i in audit_html(f'<img src="a.jpg" alt="{alt}">')), alt)
        self.assertTrue(any("filename-like" in i for i in audit_html('<img src="a.jpg" alt="a.jpg">')))
        self.assertTrue(any("one-character" in i for i in audit_html('<img src="a.jpg" alt="图">')))

    def test_hidden_image_with_alt_and_lazy_lcp(self):
        self.assertTrue(any("non-empty alt" in i for i in audit_html('<img src="a.jpg" alt="描述" aria-hidden="true">')))
        self.assertTrue(any("LCP image marked lazy" in i for i in audit_html('<img src="a.jpg" alt="描述" fetchpriority="high" loading="lazy">')))

    def test_svg_naming(self):
        self.assertTrue(any("role=img SVG" in i for i in audit_html('<svg role="img"></svg>')))
        self.assertEqual(audit_html('<svg role="img" aria-label="图示"></svg>'), [])
        self.assertEqual(audit_html('<svg role="img" aria-labelledby="t"><title id="t">图示</title></svg>'), [])
        self.assertTrue(any("neither role=img" in i for i in audit_html('<svg><path d="M0 0"/></svg>')))
        self.assertEqual(audit_html('<svg aria-hidden="true"><path d="M0 0"/></svg>'), [])

    def test_input_image(self):
        self.assertTrue(any("input type=image" in i for i in audit_html('<input type="image" src="a.png">')))

    def test_empty_links(self):
        self.assertTrue(any("link without accessible name" in i for i in audit_html('<a href="/x"><img src="a.jpg" alt="" aria-hidden="true"></a>')))
        self.assertEqual(audit_html('<a href="/x" aria-label="首页"><img src="a.jpg" alt="" aria-hidden="true"></a>'), [])
        self.assertEqual(audit_html('<a href="/x"><img src="a.jpg" alt="波尔多产区"></a>'), [])
        self.assertEqual(audit_html('<a href="/x">文字</a>'), [])


class TestRealBuild(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not DIST.exists():
            raise unittest.SkipTest("site build not present")
        cls.result = a11y.audit(DIST)

    def test_no_issues(self):
        self.assertEqual(self.result["issues"], [])

    def test_all_pages_scanned(self):
        # Radar collection grows the static page count continuously; derive the
        # expected count from dist instead of pinning a stale number.
        self.assertEqual(self.result["pages"], len(list(DIST.rglob("*.html"))))

    def test_report_is_current(self):
        self.assertEqual(a11y.main(["--dist", str(DIST), "--check"]), 0)

    def test_report_states_rules(self):
        text = REPORT.read_text(encoding="utf-8")
        for phrase in ("空 alt 仅允许用于显式装饰图", "不得是通用词", "aria-labelledby", "问题数"):
            self.assertIn(phrase, text)


class TestSourceContracts(unittest.TestCase):
    def test_responsive_image_requires_alt(self):
        source = RESPONSIVE.read_text(encoding="utf-8")
        self.assertIn("alt: string;", source)
        self.assertNotIn("alt?: string", source)

    def test_atlas_photo_alt_names_the_entity(self):
        source = ATLAS_PHOTO.read_text(encoding="utf-8")
        # Registered photos may carry an explicit subject (e.g. a bottle);
        # otherwise the alt names the entity and the real-photo nature.
        self.assertIn("alt={image.alt ?? `${name}${typeLabel}实景照片`}", source)

    def test_grape_page_alt_names_part(self):
        source = GRAPE_PAGE.read_text(encoding="utf-8")
        self.assertIn("alt={`${g.zh}果串`}", source)
        self.assertIn("alt={`${g.zh}叶片`}", source)

    def test_ci_runs_audit_after_build(self):
        text = CI.read_text(encoding="utf-8")
        self.assertIn("a11y_image_audit.py --dist dist --check", text)
        self.assertLess(text.index("npm run build"), text.index("a11y_image_audit.py"))

    def test_script_has_no_network(self):
        source = AUDIT.read_text(encoding="utf-8")
        for forbidden in ("requests.", "urllib.request", "urlopen", "fetch("):
            self.assertNotIn(forbidden, source)


if __name__ == "__main__":
    unittest.main()
