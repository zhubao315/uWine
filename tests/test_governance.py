import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from pipelines.cli import cmd_validate  # noqa: E402
from pipelines.verification.checker import find_forbidden  # noqa: E402

SECRET_PATTERNS = [
    re.compile(r"sk-[A-Za-z0-9]{16,}"),
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY"),
    re.compile(r"ghp_[A-Za-z0-9]{20,}"),
]


class TestGovernance(unittest.TestCase):
    def test_validate_passes(self):
        self.assertEqual(cmd_validate(None), 0)

    def test_variables_are_twelve_sourced(self):
        data = json.loads((ROOT / "data" / "curated" / "variables.json").read_text(encoding="utf-8"))
        items = data["variables"]
        self.assertEqual(len(items), 12)
        self.assertEqual(sorted(v["chapter"] for v in items), list(range(1, 13)))
        for v in items:
            self.assertEqual(v["status"], "sourced")
            self.assertTrue(v["source_note"])

    def test_examples_have_no_forbidden_claims(self):
        for path in (ROOT / "data" / "examples").glob("*.json"):
            text = path.read_text(encoding="utf-8")
            self.assertEqual(find_forbidden(text), [], f"{path.name} contains forbidden phrases")

    def test_no_secrets_in_repo(self):
        skip_dirs = {"node_modules", "dist", ".git", "__pycache__"}
        hits = []
        for path in ROOT.rglob("*"):
            if path.is_dir() or any(p in skip_dirs for p in path.parts):
                continue
            if path.suffix not in {".md", ".json", ".py", ".yaml", ".yml", ".toml", ".astro", ".ts", ".tsx", ".css", ".mjs"}:
                continue
            try:
                text = path.read_text(encoding="utf-8")
            except (UnicodeDecodeError, OSError):
                continue
            for pat in SECRET_PATTERNS:
                if pat.search(text):
                    hits.append(f"{path.relative_to(ROOT)}: {pat.pattern}")
        self.assertEqual(hits, [])

    def test_gitignore_covers_secrets_and_vault(self):
        text = (ROOT / ".gitignore").read_text(encoding="utf-8")
        for needle in (".env", "node_modules/", "dist/", ".runtime/"):
            self.assertIn(needle, text)


if __name__ == "__main__":
    unittest.main()
