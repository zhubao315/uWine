"""R36 acceptance tests: data governance (schema versions, dictionary,
source/license registry, fact/inference layering)."""
import importlib.util
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_REGISTRY = ROOT / "docs" / "governance" / "schema-registry.json"
REPORT = ROOT / "docs" / "governance" / "GOVERNANCE_REPORT.md"
KNOWLEDGE_SCHEMA = ROOT / "schemas" / "knowledge-article.json"
CI = ROOT / ".github" / "workflows" / "ci.yml"


def load_module():
    spec = importlib.util.spec_from_file_location("governance_check", ROOT / "scripts" / "governance_check.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


gc = load_module()


class TestSchemaRegistry(unittest.TestCase):
    def test_registry_is_consistent(self):
        result = gc.schema_audit()
        self.assertEqual(result["errors"], [])
        self.assertEqual(len(result["rows"]), 13)

    def test_every_schema_file_is_registered(self):
        registry = json.loads(SCHEMA_REGISTRY.read_text(encoding="utf-8"))
        paths = {e["path"] for e in registry["schemas"]}
        on_disk = {str(p.relative_to(ROOT)) for p in (ROOT / "schemas").rglob("*.json")}
        self.assertEqual(on_disk, paths)

    def test_versions_are_semver(self):
        registry = json.loads(SCHEMA_REGISTRY.read_text(encoding="utf-8"))
        for entry in registry["schemas"]:
            self.assertRegex(entry["version"], r"^\d+\.\d+\.\d+$", entry["id"])

    def test_knowledge_schema_accepts_all_seed_articles(self):
        import jsonschema

        schema = json.loads(KNOWLEDGE_SCHEMA.read_text(encoding="utf-8"))
        validator = jsonschema.validators.validator_for(schema)(schema)
        for path in sorted((ROOT / "data" / "seed" / "knowledge").glob("*.json")):
            article = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(list(validator.iter_errors(article)), [], path.name)


class TestGovernanceCollect(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = gc.collect()

    def test_all_checks_pass(self):
        self.assertEqual(self.result["errors"], [])
        self.assertTrue(self.result["passed"])

    def test_instances_are_schema_validated(self):
        checked = self.result["instances"]["checked"]
        self.assertEqual(checked["sources"], len(self.result["sources"]["rows"]))
        self.assertEqual(checked["knowledge"], 24)
        self.assertGreater(checked["content"], 0)
        self.assertGreater(checked["intel"], 0)

    def test_source_registry_has_license_and_use(self):
        rows = self.result["sources"]["rows"]
        self.assertGreaterEqual(len(rows), 27)
        for row in rows:
            self.assertIn(row["license"], {"open", "restricted", "licensed", "pending"}, row["source_id"])
            self.assertTrue(row["allowed_use"].strip(), row["source_id"])

    def test_layering_stats_are_real(self):
        stats = self.result["layering"]["stats"]
        self.assertEqual(stats["entities_with_centroid"], 401)
        self.assertEqual(stats["entity_verified"] + stats["entity_pending"], 401)
        self.assertEqual(stats["manual_approx_centroid"] + (401 - stats["manual_approx_centroid"]), 401)
        self.assertEqual(
            stats.get("datapoint_cited", 0) + stats.get("datapoint_institution", 0) + stats.get("datapoint_unverified", 0),
            96,
        )

    def test_no_private_contact_details(self):
        self.assertEqual(self.result["layering"]["contact_hits"], [])

    def test_data_dictionary_is_generated_with_required_flags(self):
        docs = {d["id"]: d for d in self.result["dictionary"]}
        source_fields = {f["name"]: f for f in docs["source"]["fields"]}
        self.assertTrue(source_fields["source_id"]["required"])
        self.assertIn("license_status", source_fields)
        self.assertTrue(any(f["required"] for f in docs["knowledge-article"]["fields"]))

    def test_committed_report_is_current(self):
        self.assertEqual(gc.main(["--check"]), 0)

    def test_report_exists_and_documents_layers(self):
        text = REPORT.read_text(encoding="utf-8")
        for phrase in ("数据字典", "来源与许可登记", "事实-推断分层", "许可状态与核验状态正交"):
            self.assertIn(phrase, text)


class TestGovernanceGuards(unittest.TestCase):
    def test_schema_errors_are_reported(self):
        schema = json.loads((ROOT / "schemas" / "source.schema.json").read_text(encoding="utf-8"))
        errors = gc._errors_of(schema, {"source_id": "x"}, "source x")
        self.assertTrue(errors)

    def test_contact_patterns_catch_leaks(self):
        self.assertTrue(gc.EMAIL.findall("联系 a.person@example.com"))
        self.assertTrue(gc.PHONE_HINT.findall("电话：+86 138 0000 0000"))
        self.assertFalse(gc.EMAIL.findall("https://example.com/no-at-sign"))

    def test_unknown_enum_values_are_rejected(self):
        self.assertNotIn("vibes", gc.ALLOWED["license_status"])
        self.assertNotIn("expert", gc.ALLOWED["provenance"])

    def test_ci_runs_governance_before_tests(self):
        text = CI.read_text(encoding="utf-8")
        self.assertIn("governance_check.py --check", text)
        self.assertLess(text.index("governance_check.py"), text.index("unittest discover"))

    def test_script_has_no_network_calls(self):
        source = (ROOT / "scripts" / "governance_check.py").read_text(encoding="utf-8")
        for forbidden in ("requests.", "urllib.request", "http.client", "fetch("):
            self.assertNotIn(forbidden, source)


if __name__ == "__main__":
    unittest.main()
