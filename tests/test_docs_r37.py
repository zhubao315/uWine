"""R37 acceptance tests: repository engineering docs stay truthful."""
import importlib.util
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
README = ROOT / "README.md"
README_ZH = ROOT / "README.zh-CN.md"
CHANGELOG = ROOT / "CHANGELOG.md"
ROADMAP = ROOT / "ROADMAP.md"
CONTRIBUTING = ROOT / "CONTRIBUTING.md"
CI = ROOT / ".github" / "workflows" / "ci.yml"
DIST = ROOT / "apps" / "site" / "dist"

spec = importlib.util.spec_from_file_location("docs_check", ROOT / "scripts" / "docs_check.py")
docs_check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(docs_check)


class TestDocumentationConsistency(unittest.TestCase):
    def test_all_relative_links_resolve(self):
        self.assertEqual(docs_check.check_links(), [])

    def test_status_blocks_are_current(self):
        self.assertEqual(docs_check.check_status(None), [])
        if DIST.exists():
            self.assertEqual(docs_check.check_status(DIST), [])

    def test_static_test_count_matches_discovery(self):
        import unittest as ut

        suite = ut.defaultTestLoader.discover(str(ROOT / "tests"))
        self.assertEqual(docs_check.count_python_tests(), suite.countTestCases())

    def test_node_test_count_is_positive(self):
        self.assertGreater(docs_check.count_node_tests(), 0)

    def test_metrics_are_real_counts(self):
        metrics = docs_check.compute_metrics(DIST if DIST.exists() else None)
        self.assertEqual(metrics["葡萄品种 Grapes"], 108)
        self.assertEqual(metrics["产区/法定产区/国家 Regions"], 280)
        self.assertEqual(metrics["酒庄 Wineries"], 121)
        self.assertEqual(metrics["12 变量 Variables"], 12)
        self.assertEqual(metrics["术语 Glossary terms"], 51)
        if DIST.exists():
            self.assertEqual(metrics["静态页面 Static pages"], len(list(DIST.rglob("*.html"))))

    def test_readmes_no_longer_claim_six_pages(self):
        for path in (README, README_ZH):
            text = path.read_text(encoding="utf-8")
            self.assertNotIn("6 core pages", text)
            self.assertNotIn("6 个核心页", text)
            self.assertIn("STATUS:BEGIN", text)
            self.assertIn("STATUS:END", text)

    def test_changelog_records_the_optimization_program(self):
        text = CHANGELOG.read_text(encoding="utf-8")
        for token in ("R22–R41", "Task-oriented primary navigation", "Tasting Lab", "Data governance"):
            self.assertIn(token, text)

    def test_roadmap_reflects_current_site(self):
        text = ROADMAP.read_text(encoding="utf-8")
        self.assertIn("task-oriented six-entry IA", text)
        self.assertNotIn("GitHub Pages site, six core pages", text)

    def test_contributing_lists_generated_artifact_checks(self):
        text = CONTRIBUTING.read_text(encoding="utf-8")
        for command in ("governance_check.py --check", "relation_report.py --check", "js_budget.py", "docs_check.py"):
            self.assertIn(command, text)

    def test_ci_runs_docs_check_after_build(self):
        text = CI.read_text(encoding="utf-8")
        self.assertIn("docs_check.py --dist dist --check", text)
        self.assertLess(text.index("npm run build"), text.index("docs_check.py"))


class TestDocsCheckMechanics(unittest.TestCase):
    def test_broken_link_is_detected(self):
        with tempfile.TemporaryDirectory() as tmp:
            page = Path(tmp) / "page.md"
            page.write_text("[ok](existing.md) [bad](missing.md)\n```\n[fenced](ignored.md)\n```\n", encoding="utf-8")
            (Path(tmp) / "existing.md").write_text("x", encoding="utf-8")
            broken = docs_check.check_links([page])
            self.assertEqual(len(broken), 1)
            self.assertIn("missing.md", broken[0])

    def test_status_block_roundtrip(self):
        block = docs_check.render_block({"A": 1, "B": 2})
        text = docs_check.replace_block("# Title\n", block)
        self.assertEqual(docs_check.parse_status(text), {"A": 1, "B": 2})
        replaced = docs_check.replace_block(text, docs_check.render_block({"A": 3, "B": 2}))
        self.assertEqual(docs_check.parse_status(replaced), {"A": 3, "B": 2})

    def test_status_mismatch_is_reported(self):
        metrics = docs_check.compute_metrics(None)
        wrong = {k: v + 1 for k, v in metrics.items()}
        with tempfile.TemporaryDirectory() as tmp:
            for name in ("README.md", "README.zh-CN.md"):
                (Path(tmp) / name).write_text(docs_check.replace_block("# x\n", docs_check.render_block(wrong)), encoding="utf-8")
            original = docs_check.READMES
            try:
                docs_check.READMES = [Path(tmp) / "README.md", Path(tmp) / "README.zh-CN.md"]
                problems = docs_check.check_status(None)
            finally:
                docs_check.READMES = original
        self.assertTrue(problems)


if __name__ == "__main__":
    unittest.main()
