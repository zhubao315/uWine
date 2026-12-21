"""R59 acceptance tests: visual consistency audit (tokens, AA opacity, ids, h1)."""
import importlib.util
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "apps" / "site" / "src"
REPORT = ROOT / "docs" / "visual" / "CONSISTENCY_REPORT.md"
HOME = SITE / "pages" / "index.astro"
GLOBAL_CSS = SITE / "styles" / "global.css"
CI = ROOT / ".github" / "workflows" / "ci.yml"

spec = importlib.util.spec_from_file_location("visual_consistency", ROOT / "scripts" / "visual_consistency.py")
vc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(vc)


class TestRealScan(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = vc.audit()

    def test_no_drift(self):
        self.assertEqual(self.result["findings"], [])
        self.assertEqual(self.result["counts"], {})

    def test_map_exception_is_explicit(self):
        self.assertEqual(len(self.result["allowed"]), 9)
        for item in self.result["allowed"]:
            self.assertEqual(item["file"], "apps/site/src/components/AtlasMap.tsx")
            self.assertIn("MapLibre", item["reason"])

    def test_report_is_current(self):
        self.assertEqual(vc.main(["--check"]), 0)

    def test_report_documents_exception(self):
        text = REPORT.read_text(encoding="utf-8")
        for phrase in ("已登记例外", "问题清单", "MapLibre"):
            self.assertIn(phrase, text)


class TestDetectors(unittest.TestCase):
    def test_palette_regex(self):
        for bad in ("bg-rose-500", "text-gray-700", "border-red-200"):
            self.assertTrue(vc.PALETTE.search(bad), bad)
        for good in ("bg-vine-dark", "text-sun-dark", "border-sun/70", "text-ink/80"):
            self.assertFalse(vc.PALETTE.search(good), good)

    def test_audit_flags_synthetic_drift(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "bad.astro").write_text(
                '<h1>a</h1><h1>b</h1><p id="x"></p><p id="x"></p>'
                '<span class="text-ink/50 bg-red-100 text-[#123456]">x</span>'
                '<div style="color:#abcdef"></div>',
                encoding="utf-8",
            )
            original = vc.SRC
            try:
                vc.SRC = root
                result = vc.audit()
            finally:
                vc.SRC = original
        kinds = {f["kind"] for f in result["findings"]}
        for kind in ("sub-aa-opacity", "raw-palette", "arbitrary-hex", "inline-hex", "duplicate-id", "multiple-h1"):
            self.assertIn(kind, kinds)

    def test_hero_colours_are_centralised(self):
        home = HOME.read_text(encoding="utf-8")
        css = GLOBAL_CSS.read_text(encoding="utf-8")
        self.assertNotRegex(home, r"\[#[0-9a-fA-F]{3,6}\]")
        for cls in ("hero-fg", "hero-fg-soft", "hero-accent", "hero-cta", "hero-outline"):
            self.assertIn(f".{cls} ", css)
        self.assertIn("--hero-fg:", css)

    def test_raw_red_palette_removed_from_components(self):
        for path in (SITE / "components" / "SommelierApp.tsx", SITE / "components" / "TastingLab.tsx"):
            self.assertIsNone(vc.PALETTE.search(path.read_text(encoding="utf-8")), path.name)

    def test_ci_runs_consistency_check(self):
        self.assertIn("visual_consistency.py --check", CI.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
