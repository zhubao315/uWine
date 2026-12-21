"""R35 acceptance tests: JS/CSS budget and lazy-loading rules."""
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUDGET = ROOT / "docs" / "performance" / "js-budget.json"
REPORT = ROOT / "docs" / "performance" / "JS_BUDGET.md"
DIST = ROOT / "apps" / "site" / "dist"
ATLAS_MAP = ROOT / "apps" / "site" / "src" / "components" / "AtlasMap.tsx"
GLOBAL_CSS = ROOT / "apps" / "site" / "src" / "styles" / "global.css"
CI = ROOT / ".github" / "workflows" / "ci.yml"

spec = importlib.util.spec_from_file_location("js_budget", ROOT / "scripts" / "js_budget.py")
js_budget = importlib.util.module_from_spec(spec)
spec.loader.exec_module(js_budget)


def write(path: Path, text: str = "x") -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


class TestBudgetConfig(unittest.TestCase):
    def test_budget_file_is_valid(self):
        data = json.loads(BUDGET.read_text(encoding="utf-8"))
        for key in ("total_js_kb", "css_kb", "largest_chunk_kb", "per_chunk_kb", "updated"):
            self.assertIn(key, data)
        self.assertGreater(data["total_js_kb"], 0)
        for prefix, value in data["per_chunk_kb"].items():
            self.assertGreater(value, 0, prefix)

    def test_report_exists_and_states_scope(self):
        text = REPORT.read_text(encoding="utf-8")
        self.assertIn("按需加载", text)
        self.assertIn("不做静默豁免", text)

    def test_ci_enforces_budget_after_build(self):
        text = CI.read_text(encoding="utf-8")
        self.assertIn("js_budget.py --dist dist --check", text)
        self.assertLess(text.index("npm run build"), text.index("js_budget.py"))


class TestMeasureAndEvaluate(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dist = Path(self.tmp.name)
        write(self.dist / "_astro" / "client.aaa.js", "a" * 100)
        write(self.dist / "_astro" / "maplibre-gl.bbb.js", "b" * 200)
        write(self.dist / "_astro" / "TastingLab.ccc.js", "c" * 50)
        write(self.dist / "_astro" / "SommelierApp.ddd.js", "d" * 40)
        write(self.dist / "_astro" / "site.eee.css", "e" * 30)
        write(
            self.dist / "index.html",
            '<script src="/_astro/client.aaa.js"></script><astro-island component-url="/_astro/TastingLab.ccc.js"></astro-island>',
        )
        write(
            self.dist / "discovery" / "index.html",
            '<astro-island component-url="/_astro/TastingLab.ccc.js"></astro-island>',
        )
        write(
            self.dist / "radar" / "index.html",
            '<astro-island component-url="/_astro/maplibre-gl.bbb.js"></astro-island>',
        )

    def tearDown(self):
        self.tmp.cleanup()

    def test_measure_sizes(self):
        measured = js_budget.measure(self.dist)
        self.assertEqual(measured["chunk_count"], 4)
        self.assertEqual(measured["js_total_kb"], round(390 / 1024, 1))
        self.assertEqual(measured["css_total_kb"], round(30 / 1024, 1))
        self.assertEqual(measured["largest_chunk"], "maplibre-gl")
        self.assertEqual(measured["page_count"], 3)

    def test_lazy_load_violations_are_detected(self):
        measured = js_budget.measure(self.dist)
        joined = " | ".join(measured["island_violations"])
        self.assertIn("TastingLab loaded on index.html", joined)
        self.assertIn("maplibre-gl loaded on radar/index.html", joined)
        self.assertNotIn("TastingLab loaded on discovery/index.html", joined)

    def test_evaluate_flags_over_budget(self):
        measured = js_budget.measure(self.dist)
        budgets = {
            "total_js_kb": 0.1,
            "css_kb": 0.1,
            "largest_chunk_kb": 0.1,
            "per_chunk_kb": {"client": 0.01},
        }
        rows = js_budget.evaluate(measured, budgets)
        self.assertTrue(any(not r["ok"] for r in rows))
        self.assertEqual(sum(1 for r in rows if r["name"] == "按需加载"), 2)

    def test_report_is_deterministic(self):
        measured = js_budget.measure(self.dist)
        budgets = js_budget.load_budgets()
        rows = js_budget.evaluate(measured, budgets)
        self.assertEqual(js_budget.render_report(measured, budgets, rows), js_budget.render_report(measured, budgets, rows))


class TestRealBuild(unittest.TestCase):
    def test_committed_budgets_hold_for_current_build(self):
        if not DIST.exists():
            self.skipTest("site build not present")
        measured = js_budget.measure(DIST)
        rows = js_budget.evaluate(measured, js_budget.load_budgets())
        bad = [r for r in rows if not r["ok"]]
        self.assertEqual(bad, [], bad)


class TestLazyLoadingAndMotion(unittest.TestCase):
    def test_maplibre_is_dynamically_imported(self):
        source = ATLAS_MAP.read_text(encoding="utf-8")
        self.assertIn("import('maplibre-gl')", source)

    def test_reduced_motion_stops_infinite_animations(self):
        css = GLOBAL_CSS.read_text(encoding="utf-8")
        self.assertIn("prefers-reduced-motion: reduce", css)
        self.assertIn("animation-iteration-count: 1 !important", css)


if __name__ == "__main__":
    unittest.main()
