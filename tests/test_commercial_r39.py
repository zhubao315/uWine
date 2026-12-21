"""R39 acceptance tests: commercial roadmap + honest feature matrix."""
import importlib.util
import re
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
ROADMAP = ROOT / "docs" / "product" / "COMMERCIAL_ROADMAP.md"
BUSINESS = ROOT / "apps" / "site" / "src" / "pages" / "business" / "index.astro"
FEATURE_YAML = ROOT / "docs" / "product" / "feature-status.yaml"
FEATURE_TS = ROOT / "apps" / "site" / "src" / "lib" / "feature-status.generated.ts"
CI = ROOT / ".github" / "workflows" / "ci.yml"
GOV_REPORT = ROOT / "docs" / "governance" / "GOVERNANCE_REPORT.md"


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


gc = load_module("governance_check", ROOT / "scripts" / "governance_check.py")
gen = load_module("generate_feature_status", ROOT / "scripts" / "generate_feature_status.py")


class TestCommercialRoadmap(unittest.TestCase):
    def setUp(self):
        self.text = ROADMAP.read_text(encoding="utf-8")
        self.business = BUSINESS.read_text(encoding="utf-8")

    def test_roadmap_exists_with_required_sections(self):
        for phrase in ("定位与非目标", "目标客户", "免费与付费边界", "定价假设", "收入顺序", "路线图与阶段门槛", "功能矩阵映射", "风险与合规边界"):
            self.assertIn(phrase, self.text)

    def test_prices_are_identical_to_the_business_page(self):
        pattern = re.compile(r"¥[0-9,–-]+")
        self.assertEqual(set(pattern.findall(self.text)), set(pattern.findall(self.business)))

    def test_prices_and_metrics_are_labels_as_unvalidated(self):
        self.assertIn("未验证", self.text)
        self.assertIn("未测量", self.text)
        self.assertIn("不构成报价或承诺", self.text)

    def test_no_fabricated_traction(self):
        for forbidden in ("ARR", "MRR", "估值", "融资额", "付费用户数", "转化率："):
            self.assertNotIn(forbidden, self.text, forbidden)
        # No bare percentage claims about the market.
        self.assertNotRegex(self.text, r"\d+\s*%\s*(?:转化|留存|增长|市场)")

    def test_business_page_reads_the_generated_matrix(self):
        self.assertIn("FEATURE_MATRIX", self.business)
        self.assertIn("产品与功能矩阵（真实状态）", self.business)
        self.assertIn("不在此页手写数字", self.business)
        self.assertNotRegex(self.business, r"已交付\s*\d+\s*项")

    def test_business_page_still_marks_test_prices(self):
        self.assertIn("测试价格（假设，未验证）", self.business)
        self.assertIn("不代表市场定价已经成立", self.business)


class TestFeatureMatrixHonesty(unittest.TestCase):
    def test_matrix_audit_passes(self):
        result = gc.feature_matrix_audit()
        self.assertEqual(result["errors"], [])
        self.assertEqual(result["modules"], 8)
        self.assertEqual(result["features"], 51)

    def test_verified_only_for_delivered_statuses(self):
        data = yaml.safe_load(FEATURE_YAML.read_text(encoding="utf-8"))
        for module in data["modules"].values():
            for feature in module["features"]:
                if feature.get("verified"):
                    self.assertIn(feature["status"], {"completed", "local-rules-only"}, feature["id"])

    def test_planned_features_are_not_verified(self):
        data = yaml.safe_load(FEATURE_YAML.read_text(encoding="utf-8"))
        for module in data["modules"].values():
            for feature in module["features"]:
                if feature["status"] == "planned":
                    self.assertFalse(feature["verified"], feature["id"])
                    self.assertTrue(feature["next_steps"], feature["id"])

    def test_generated_typescript_is_current(self):
        self.assertEqual(gen.main(["--check"]), 0)

    def test_ci_checks_generated_matrix(self):
        self.assertIn("generate_feature_status.py --check", CI.read_text(encoding="utf-8"))

    def test_governance_report_documents_matrix(self):
        text = GOV_REPORT.read_text(encoding="utf-8")
        self.assertIn("## 5. 功能矩阵诚实标注", text)
        self.assertIn("| verified=true | 44 |", text)


if __name__ == "__main__":
    unittest.main()
