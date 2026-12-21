"""R60 acceptance tests: image engineering acceptance report."""
import importlib.util
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "docs" / "visual" / "IMAGE_ACCEPTANCE.md"
INDEX = ROOT / "docs" / "visual" / "README.md"
CI = ROOT / ".github" / "workflows" / "ci.yml"

spec = importlib.util.spec_from_file_location("image_acceptance", ROOT / "scripts" / "image_acceptance.py")
acc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(acc)


class TestAcceptance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = acc.collect()

    def test_all_static_audits_pass(self):
        self.assertTrue(self.result["passed"])
        self.assertEqual(self.result["audit"]["errors"], [])
        self.assertEqual(self.result["rights"]["errors"], [])
        self.assertEqual(self.result["variants"]["errors"], [])

    def test_numbers_come_from_real_audits(self):
        stats = self.result["audit"]["stats"]
        cov = self.result["audit"]["coverage"]
        self.assertEqual(stats["assets"], 401)
        self.assertEqual(stats["local_assets"], 148)
        self.assertEqual(cov["grapes_with_cluster"], 32)
        self.assertEqual(cov["grapes_with_leaf"], 18)
        self.assertEqual(cov["articles_with_completed_diagram"], 24)
        self.assertEqual(self.result["rights"]["entries"], 193)
        self.assertEqual(self.result["rights"]["mismatches"], 0)
        self.assertEqual(self.result["variants"]["count"], 59)

    def test_report_is_current(self):
        self.assertEqual(acc.main(["--check"]), 0)

    def test_report_contains_required_sections_and_gaps(self):
        text = REPORT.read_text(encoding="utf-8")
        for phrase in (
            "资产清单",
            "覆盖率（真实计数）",
            "版权与署名",
            "性能（WebP 变体）",
            "已知缺口（不隐藏）",
            "酒庄图片 0/59",
            "235 张 Atlas 图片仍为外链",
            "8 张品种图片因无法确认对应品种处于待复核",
            "尚无 LICENSE",
            "不用 AI 图冒充",
        ):
            self.assertIn(phrase, text)

    def test_report_does_not_claim_full_photography(self):
        text = REPORT.read_text(encoding="utf-8")
        self.assertIn("摄影覆盖率仍然低", text)
        self.assertNotIn("品种配图已全部完成", text)

    def test_visual_docs_index_links_all_reports(self):
        text = INDEX.read_text(encoding="utf-8")
        for doc in ("IMAGE_SYSTEM.md", "IMAGE_LICENSING.md", "IMAGE_ACCEPTANCE.md", "IMAGE_AUDIT.md", "ALT_AUDIT.md", "CONSISTENCY_REPORT.md", "image-manifest.json"):
            self.assertIn(doc, text)

    def test_ci_checks_acceptance_report(self):
        self.assertIn("image_acceptance.py --check", CI.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
