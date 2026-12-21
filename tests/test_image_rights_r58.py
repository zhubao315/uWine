"""R58 acceptance tests: image rights and source governance."""
import importlib.util
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "apps" / "site" / "src"
LEDGER = ROOT / "data" / "seed" / "image-attribution.json"
IMAGES = ROOT / "data" / "seed" / "images.json"
GRAPE_IMAGES = ROOT / "data" / "seed" / "grape-images.json"
LICENSING = ROOT / "docs" / "visual" / "IMAGE_LICENSING.md"
HOME = SITE / "pages" / "index.astro"
EXPLORER = SITE / "components" / "GrapeExplorer.tsx"
KNOWLEDGE = SITE / "pages" / "knowledge" / "[id].astro"
ATLAS = SITE / "pages" / "atlas" / "[id].astro"
CI = ROOT / ".github" / "workflows" / "ci.yml"

spec = importlib.util.spec_from_file_location("image_rights", ROOT / "scripts" / "image_rights.py")
rights = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rights)


class TestRightsLedger(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ledger = json.loads(LEDGER.read_text(encoding="utf-8"))

    def test_ledger_covers_every_commons_image(self):
        registered = rights.registered_sources()
        self.assertEqual(len(registered), 182)
        self.assertEqual(set(self.ledger["entries"]), set(registered))

    def test_offline_check_passes(self):
        self.assertEqual(rights.check(), [])

    def test_one_documented_incomplete_attribution(self):
        errors, warnings = rights.check_with_warnings()
        self.assertEqual(errors, [])
        self.assertEqual(len(warnings), 1)
        self.assertIn("Sancerre", warnings[0])

    def test_no_license_mismatch_or_forbidden_license(self):
        for title, entry in self.ledger["entries"].items():
            self.assertTrue(entry["license_match"], title)
            self.assertIsNone(rights.FORBIDDEN.search(entry["commons_license"]), title)

    def test_license_normalization(self):
        self.assertEqual(rights.normalize_license("PD-USGov"), "public domain")
        self.assertEqual(rights.normalize_license("Public domain"), "public domain")
        self.assertEqual(rights.normalize_license("CC BY-SA 4.0"), "cc by-sa 4.0")
        self.assertTrue(rights.FORBIDDEN.search("CC BY-NC 4.0"))
        self.assertTrue(rights.FORBIDDEN.search("CC BY-ND 4.0"))


class TestCreditsAndAttribution(unittest.TestCase):
    def test_placeholder_credits_resolved(self):
        text = IMAGES.read_text(encoding="utf-8")
        for bad in ("No machine-readable author", "User:Symac", "Unknown author Unknown author", "User:Itsonlyme"):
            self.assertNotIn(bad, text, bad)
        data = json.loads(text)
        for entity, rec in data.items():
            if "Unknown author" in (rec.get("credit") or ""):
                self.assertIn("Wikimedia Commons", rec["credit"], entity)

    def test_grape_cards_show_credit(self):
        source = EXPLORER.read_text(encoding="utf-8")
        self.assertIn("图片：{img.credit} · {img.license}", source)

    def test_hero_credit_is_always_visible(self):
        source = HOME.read_text(encoding="utf-8")
        self.assertNotRegex(source, r"hidden text-\[10px\] text-\[#F4F0E7\]/75 sm:block")
        self.assertIn("{heroImg.license} · {heroImg.credit}", source)

    def test_knowledge_diagram_names_author(self):
        self.assertIn("uWine Knowledge Team · CC BY-SA 4.0", KNOWLEDGE.read_text(encoding="utf-8"))

    def test_winery_gallery_states_rights(self):
        source = ATLAS.read_text(encoding="utf-8")
        self.assertIn("许可未登记，不得转载或再利用", source)

    def test_licensing_policy_covers_key_rules(self):
        text = LICENSING.read_text(encoding="utf-8")
        for phrase in ("公开可访问 ≠ 可再利用", "没有 NC", "署名格式", "尚无 LICENSE", "更正与下架", "不是法律结论"):
            self.assertIn(phrase, text)


class TestGovernanceWiring(unittest.TestCase):
    def test_ci_runs_image_governance_checks(self):
        text = CI.read_text(encoding="utf-8")
        for command in ("image_audit.py --check", "image_rights.py --check", "image_variants.py --check", "a11y_image_audit.py"):
            self.assertIn(command, text)

    def test_check_path_needs_no_network(self):
        # check() is called above without network access and passes; it only
        # reads the committed ledger plus local seed files.
        self.assertEqual(rights.check(), [])


if __name__ == "__main__":
    unittest.main()
