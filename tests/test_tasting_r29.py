"""R29 acceptance tests: structured tasting lab (visual/aroma/palate/finish),
JSON import/export with legacy compatibility, tasting report and the
preference-profile small-sample guard.

These are contract tests over the shipped source plus the data-layer module;
the behavioural coverage of the pure functions lives in
apps/site/tests/tasting-lab.test.ts (Node test runner).
"""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COMPONENT = ROOT / "apps" / "site" / "src" / "components" / "TastingLab.tsx"
LIB = ROOT / "apps" / "site" / "src" / "lib" / "tasting-lab.ts"
PAGE = ROOT / "apps" / "site" / "src" / "pages" / "discovery" / "index.astro"
NODE_TEST = ROOT / "apps" / "site" / "tests" / "tasting-lab.test.ts"


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


class TestTastingLabSources(unittest.TestCase):
    def setUp(self):
        self.component = read(COMPONENT)
        self.lib = read(LIB)

    def test_files_exist(self):
        for path in (COMPONENT, LIB, PAGE, NODE_TEST):
            self.assertTrue(path.is_file(), path)

    def test_component_uses_shared_data_layer(self):
        self.assertIn("from '../lib/tasting-lab'", self.component)

    def test_legacy_storage_key_preserved(self):
        # Existing users' records live under this key; changing it would
        # silently hide their data.
        self.assertIn("export const TASTING_STORAGE_KEY = 'uwine-tasting-records-v1';", self.lib)
        self.assertIn("TASTING_STORAGE_KEY", self.component)

    def test_structured_sections_present(self):
        for label in ("视觉", "香气", "口感", "余味"):
            self.assertIn(label, self.lib)
        for field in (
            "visual",
            "aroma",
            "palate",
            "finish",
        ):
            self.assertIn(field, self.lib)
        for control in (
            "VISUAL_CLARITY",
            "AROMA_FAMILIES",
            "PALATE_SWEETNESS",
            "FINISH_LENGTH",
        ):
            self.assertIn(control, self.component)

    def test_import_export_is_versioned_and_backward_compatible(self):
        self.assertIn("export const TASTING_SCHEMA_VERSION = 3;", self.lib)
        self.assertIn("schemaVersion: TASTING_SCHEMA_VERSION", self.lib)
        # v1 bare arrays and v2 envelopes must keep parsing.
        self.assertIn("Array.isArray(parsed)", self.lib)
        self.assertIn("records", self.lib)
        self.assertIn("兼容旧版 v1", self.component)

    def test_import_validation_rejects_bad_payloads(self):
        for token in ("validateTastingImport", "parseImportText", "skipped"):
            self.assertIn(token, self.lib)

    def test_report_and_profile_are_personal_not_objective(self):
        self.assertIn("REPORT_DISCLOSURE", self.lib)
        self.assertIn("PREFERENCE_PROFILE_DISCLOSURE", self.lib)
        self.assertIn("不构成客观品质评分", self.lib)
        self.assertIn("PREFERENCE_PROFILE_MIN_RECORDS", self.component)
        self.assertIn("样本不足", self.lib)
        self.assertIn("个人品鉴报告", self.component)
        self.assertIn("个人偏好画像", self.component)

    def test_unfilled_fields_are_marked_not_inferred(self):
        self.assertIn("'未填'", self.lib)
        self.assertIn("未填（不推断）", self.component)

    def test_no_network_or_model_calls(self):
        for source in (self.component, self.lib):
            for forbidden in (
                "fetch(",
                "XMLHttpRequest",
                "FormData(",
                "openai",
                "apiKey",
                "API_KEY",
            ):
                self.assertNotIn(forbidden, source)

    def test_no_sub_aa_text_opacity(self):
        for value in re.findall(r"text-ink/(\d+)", self.component):
            self.assertGreaterEqual(int(value), 72, f"text-ink/{value} below AA floor")

    def test_discovery_page_mounts_component(self):
        page = read(PAGE)
        self.assertIn("<TastingLab variables={variables} client:load />", page)
        self.assertIn("仅存本机浏览器", page)

    def test_node_tests_cover_compat_and_small_sample(self):
        node = read(NODE_TEST)
        for token in (
            "legacy v1 bare array",
            "v2 envelope",
            "insufficient-sample",
            "no-structured-data",
            "idempotent",
            "structuredComplete",
        ):
            self.assertIn(token, node)


if __name__ == "__main__":
    unittest.main()
