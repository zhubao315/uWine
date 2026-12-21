"""R42 acceptance tests: image asset audit, unified manifest, visual standard."""
import importlib.util
import json
import struct
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "docs" / "visual" / "image-manifest.json"
REPORT = ROOT / "docs" / "visual" / "IMAGE_AUDIT.md"
STANDARD = ROOT / "docs" / "visual" / "IMAGE_SYSTEM.md"
CI = ROOT / ".github" / "workflows" / "ci.yml"
GRAPE_PAGE = ROOT / "apps" / "site" / "src" / "pages" / "knowledge" / "grapes" / "[id].astro"

spec = importlib.util.spec_from_file_location("image_audit", ROOT / "scripts" / "image_audit.py")
ia = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ia)


class TestRealImageAudit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = ia.audit()

    def test_no_hard_errors(self):
        self.assertEqual(self.result["errors"], [])

    def test_real_counts(self):
        stats = self.result["stats"]
        self.assertEqual(stats["assets"], 402)
        self.assertEqual(stats["local_assets"], 148)
        self.assertEqual(stats["formats"], {"svg": 30, "jpeg": 59, "webp": 59})

    def test_coverage_is_reported_honestly(self):
        cov = self.result["coverage"]
        self.assertEqual(cov["grapes_total"], 108)
        self.assertEqual(cov["grapes_with_cluster"], 32)
        self.assertEqual(cov["grapes_with_leaf"], 18)
        self.assertEqual(cov["articles_with_completed_diagram"], 24)
        self.assertEqual((cov["regions_with_image"], cov["regions_total"]), (235, 280))
        self.assertEqual((cov["wineries_with_image"], cov["wineries_total"]), (19, 112))

    def test_every_local_file_is_registered_and_sized(self):
        local = [a for a in self.result["assets"] if a.get("file")]
        self.assertEqual(len(local), 148)
        for asset in local:
            self.assertTrue((ROOT / "apps" / "site" / "public" / asset["file"]).is_file(), asset["id"])
            if asset["format"] == "jpeg":
                self.assertTrue(asset["width"] and asset["height"], asset["id"])
            if asset["format"] == "svg":
                self.assertTrue(asset["width"] and asset["height"], asset["id"])

    def test_published_assets_have_rights_and_alt(self):
        for asset in self.result["assets"]:
            if asset["status"] not in {"completed", "recorded"}:
                continue
            for field in ("alt", "source", "license", "credit"):
                self.assertTrue(asset.get(field), f"{asset['id']} missing {field}")

    def test_pending_review_images_are_not_shown(self):
        # WebP variants inherit their source's status; count logical assets only.
        pending = [a for a in self.result["assets"] if a["status"] == "pending_review" and not a.get("variant_of")]
        self.assertEqual(len(pending), 8)
        for asset in pending:
            self.assertTrue(asset.get("review_note"), asset["id"])
        page = GRAPE_PAGE.read_text(encoding="utf-8")
        self.assertIn("status !== 'pending_review'", page)

    def test_no_planned_diagrams_remain_unbuilt(self):
        # R46 completed the last three planned figures; the catalog now has a
        # real file for every entry.
        planned = [a for a in self.result["assets"] if a["status"] == "planned"]
        self.assertEqual(planned, [])

    def test_manifest_and_report_are_current(self):
        self.assertEqual(ia.main(["--check"]), 0)

    def test_manifest_shape(self):
        data = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(data["meta"]["assets"], 402)
        ids = [a["id"] for a in data["assets"]]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertTrue(all("id" in a and "title" in a for a in data["assets"]))


class TestAuditMechanics(unittest.TestCase):
    def test_svg_dimensions(self):
        with tempfile.TemporaryDirectory() as tmp:
            svg = Path(tmp) / "a.svg"
            svg.write_text('<svg xmlns="http://www.w3.org/2000/svg" width="120" height="80" viewBox="0 0 120 80"></svg>', encoding="utf-8")
            info = ia.image_info(svg)
            self.assertEqual((info["format"], info["width"], info["height"]), ("svg", 120, 80))

    def test_png_dimensions(self):
        with tempfile.TemporaryDirectory() as tmp:
            png = Path(tmp) / "a.png"
            png.write_bytes(b"\x89PNG\r\n\x1a\n" + b"\x00\x00\x00\rIHDR" + struct.pack(">II", 3, 4) + b"\x08\x06\x00\x00\x00" + b"\x00\x00\x00\x00")
            info = ia.image_info(png)
            self.assertEqual((info["format"], info["width"], info["height"]), ("png", 3, 4))

    def test_identical_hashes_under_different_entities_are_errors(self):
        base = {
            "file": "images/hero/saint-emilion.jpg",
            "sha256": "same",
            "status": "recorded",
            "category": "editorial",
            "source": "https://example.com",
            "license": "CC0",
            "credit": "x",
            "title": "t",
            "alt": "a",
            "entity_ids": [],
        }
        data = {
            "assets": [dict(base, id="a"), dict(base, id="b")],
            "grapes": {}, "regions": {}, "wineries": {}, "knowledge": [],
        }
        result = ia.audit(data)
        self.assertTrue(any("identical image published as different entities" in e for e in result["errors"]))

    def test_missing_rights_are_errors(self):
        data = {
            "assets": [{"id": "x", "status": "recorded", "category": "editorial", "entity_ids": []}],
            "grapes": {}, "regions": {}, "wineries": {}, "knowledge": [],
        }
        errors = ia.audit(data)["errors"]
        for field in ("source", "license", "credit"):
            self.assertTrue(any(f"missing {field}" in e for e in errors), field)


class TestVisualStandardAndCI(unittest.TestCase):
    def test_standard_document_covers_hard_gates(self):
        text = STANDARD.read_text(encoding="utf-8")
        for phrase in ("六种资产类型", "品种图片准确性硬门槛", "85 / 100", "AI 图永远不得冒充真实照片", "不得手工编辑", "R42–R61"):
            self.assertIn(phrase, text)

    def test_report_lists_coverage_and_warnings(self):
        text = REPORT.read_text(encoding="utf-8")
        for phrase in ("覆盖率", "硬错误", "external-only image", "pending review"):
            self.assertIn(phrase, text)

    def test_ci_runs_image_audit(self):
        self.assertIn("image_audit.py --check", CI.read_text(encoding="utf-8"))

    def test_script_never_downloads_or_generates_images(self):
        source = (ROOT / "scripts" / "image_audit.py").read_text(encoding="utf-8")
        for forbidden in ("requests.", "urllib.request", "urlopen", "generate_image", "subprocess.run([\"curl"):
            self.assertNotIn(forbidden, source)


if __name__ == "__main__":
    unittest.main()
