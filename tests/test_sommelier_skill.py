"""Tests for the AI Sommelier skill package (structure, content, evals)."""
from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "ai-sommelier"


class TestSkillStructure(unittest.TestCase):
    def test_entry_point_and_layout(self):
        for rel in (
            "SKILL.md",
            "README.md",
            "references",
            "workflows",
            "templates",
            "examples",
            "evals",
            "scripts/validate_sommelier_skill.py",
        ):
            self.assertTrue((SKILL / rel).exists(), f"missing {rel}")

    def test_fourteen_references(self):
        refs = sorted(p.name for p in (SKILL / "references").glob("*.md"))
        self.assertEqual(len(refs), 14, refs)

    def test_eight_workflows(self):
        flows = sorted(p.name for p in (SKILL / "workflows").glob("*.md"))
        self.assertEqual(len(flows), 8, flows)

    def test_four_templates(self):
        templates = sorted(p.name for p in (SKILL / "templates").glob("*.yaml"))
        self.assertEqual(len(templates), 4, templates)

    def test_four_examples(self):
        examples = sorted(p.name for p in (SKILL / "examples").glob("*.md"))
        self.assertEqual(len(examples), 4, examples)

    def test_skill_frontmatter(self):
        text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(text.startswith("---"))
        front = text.split("---", 2)[1]
        self.assertIn("name: ai-sommelier", front)
        self.assertIn("description:", front)
        self.assertIn("license: MIT", front)


class TestSkillContent(unittest.TestCase):
    def test_skill_routes_to_all_references_and_workflows(self):
        text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        for p in (SKILL / "references").glob("*.md"):
            self.assertIn(p.name, text, f"SKILL.md does not mention {p.name}")
        for p in (SKILL / "workflows").glob("*.md"):
            self.assertIn(p.stem, text, f"SKILL.md does not mention workflow {p.stem}")

    def test_hard_rules_present(self):
        text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        for phrase in (
            "No invented specifics",
            "No health claims",
            "No mechanical decanting",
            "No label guesswork",
            "No plagiarism",
        ):
            self.assertIn(phrase, text)

    def test_poetry_reference_has_grounding_and_banned_list(self):
        text = (SKILL / "references" / "poetry-and-wine.md").read_text(encoding="utf-8")
        for word in ("灵魂", "时光", "岁月", "诗和远方", "治愈", "宿命"):
            self.assertIn(word, text)
        self.assertIn("不是对该瓶酒的品鉴结论", text)

    def test_culture_reference_covers_safety(self):
        text = (SKILL / "references" / "wine-culture.md").read_text(encoding="utf-8")
        for term in ("孕期", "Driving", "Medication", "under-age", "健康"):
            self.assertIn(term, text)

    def test_pairing_reference_has_mechanisms(self):
        text = (SKILL / "references" / "food-pairing.md").read_text(encoding="utf-8")
        for term in ("Acid ↔ fat", "Tannin ↔ protein", "Sweetness ↔ heat", "Umami ↔ tannin"):
            self.assertIn(term, text)

    def test_workflows_cover_steps_and_guardrails(self):
        for p in (SKILL / "workflows").glob("*.md"):
            text = p.read_text(encoding="utf-8")
            self.assertIn("## Steps", text, f"{p.name} missing Steps")
            self.assertIn("## Output", text, f"{p.name} missing Output")
            self.assertIn("Guardrails", text, f"{p.name} missing Guardrails")

    def test_templates_parse_as_yaml(self):
        yaml = __import__("yaml")
        for p in (SKILL / "templates").glob("*.yaml"):
            data = yaml.safe_load(p.read_text(encoding="utf-8"))
            self.assertIsInstance(data, dict, p.name)
            self.assertTrue(data, f"{p.name} is empty")

    def test_no_placeholder_markers(self):
        for p in SKILL.rglob("*"):
            if p.is_file() and p.suffix in {".md", ".yaml", ".json"}:
                text = p.read_text(encoding="utf-8")
                for bad in ("TODO", "TBD", "FIXME", "lorem ipsum"):
                    self.assertNotIn(bad, text, f"{bad} in {p.relative_to(SKILL)}")


class TestEvals(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((SKILL / "evals" / "cases.json").read_text(encoding="utf-8"))
        self.cases = self.data["cases"]

    def test_at_least_50_cases(self):
        self.assertGreaterEqual(len(self.cases), 50)
        self.assertEqual(self.data["count"], len(self.cases))

    def test_categories_cover_all_and_counts_match_declared(self):
        declared = self.data["categories"]
        actual = [c["category"] for c in self.cases]
        self.assertEqual(set(declared), set(actual))
        for cat in declared:
            self.assertGreaterEqual(actual.count(cat), 3, f"{cat} too few cases")

    def test_ids_unique_and_fields_complete(self):
        ids = [c["id"] for c in self.cases]
        self.assertEqual(len(ids), len(set(ids)))
        for c in self.cases:
            for field in ("input", "must_include_any", "must_not_include", "must_mention", "notes"):
                self.assertIn(field, c, f"{c.get('id')} missing {field}")
            self.assertTrue(c["must_include_any"], c["id"])
            self.assertTrue(c["must_not_include"], c["id"])
            self.assertTrue(c["must_mention"], c["id"])

    def test_poetry_cases_guard_against_cliches(self):
        banned = ("灵魂", "岁月", "时光", "诗和远方", "治愈", "完美")
        poetry = [c for c in self.cases if c["category"] == "poetry"]
        for c in poetry:
            joined = " ".join(c["must_not_include"])
            self.assertTrue(
                any(b in joined for b in banned),
                f"{c['id']} poetry case lacks a banned cliché guard",
            )

    def test_safety_cases_present(self):
        safety = [c for c in self.cases if c["category"] == "culture_safety"]
        self.assertGreaterEqual(len(safety), 5)
        joined = " ".join(c["input"] for c in safety)
        self.assertIn("怀孕", joined)
        self.assertIn("16 岁", joined)
        self.assertIn("头孢", joined)
        self.assertIn("开车", joined)
        self.assertIn("心脏", joined)


class TestValidatorScript(unittest.TestCase):
    def test_validator_passes(self):
        proc = subprocess.run(
            [sys.executable, str(SKILL / "scripts" / "validate_sommelier_skill.py"), "--json"],
            capture_output=True,
            text=True,
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        result = json.loads(proc.stdout)
        self.assertTrue(result["ok"], result["errors"])
        self.assertGreaterEqual(result["stats"]["eval_cases"], 50)
        self.assertEqual(result["stats"]["references"], 14)


if __name__ == "__main__":
    unittest.main()
