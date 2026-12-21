"""Regression tests for the Atlas marker CSS fix (2026-12-21).

The map island never imported MapLibre's stylesheet, so markers were laid out
in normal flow below the canvas and appeared misaligned until the map was
zoomed out. These tests pin the import and the positioning rules.
"""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "apps" / "site"
ATLAS_MAP = SITE / "src" / "components" / "AtlasMap.tsx"
GLOBAL_CSS = SITE / "src" / "styles" / "global.css"
PACKAGE = SITE / "package.json"
BUDGET = ROOT / "docs" / "performance" / "js-budget.json"
DIST = SITE / "dist"


class TestAtlasMarkerCss(unittest.TestCase):
    def test_map_stylesheet_is_imported_once(self):
        source = ATLAS_MAP.read_text(encoding="utf-8")
        self.assertEqual(source.count("import 'maplibre-gl/dist/maplibre-gl.css';"), 1)
        self.assertIn("markers are laid out in normal flow", source)

    def test_maplibre_is_a_declared_dependency(self):
        package = json.loads(PACKAGE.read_text(encoding="utf-8"))
        self.assertIn("maplibre-gl", package["dependencies"])

    def test_global_css_does_not_make_markers_static(self):
        css = GLOBAL_CSS.read_text(encoding="utf-8")
        self.assertNotRegex(css, r"maplibregl-marker[^{]*\{[^}]*position:\s*static")

    def test_built_css_contains_marker_positioning(self):
        if not DIST.exists():
            self.skipTest("site build not present")
        css = "\n".join(p.read_text(encoding="utf-8") for p in (DIST / "_astro").glob("*.css"))
        flat = re.sub(r"\s+", "", css)
        # Property order in minified CSS is not stable across toolchain versions:
        # assert on the rule's declarations, not on their order.
        marker_rule = re.search(r"\.maplibregl-marker\{([^}]*)\}", flat)
        self.assertIsNotNone(marker_rule, "MapLibre marker rule missing from built CSS")
        self.assertIn("position:absolute", marker_rule.group(1))
        map_rule = re.search(r"\.maplibregl-map\{([^}]*)\}", flat)
        self.assertIsNotNone(map_rule)
        self.assertIn("overflow:hidden", map_rule.group(1))
        self.assertIn("position:relative", map_rule.group(1))

    def test_css_budget_documents_the_official_stylesheet(self):
        budget = json.loads(BUDGET.read_text(encoding="utf-8"))
        self.assertGreaterEqual(budget["css_kb"], 120)
        self.assertIn("maplibre-gl.css", budget["note"])


if __name__ == "__main__":
    unittest.main()
