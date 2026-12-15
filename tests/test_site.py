import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "apps" / "site"


class TestSiteStructure(unittest.TestCase):
    def test_core_pages_exist(self):
        expected = [
            "src/pages/index.astro",
            "src/pages/radar/index.astro",
            "src/pages/atlas/index.astro",
            "src/pages/knowledge/index.astro",
            "src/pages/framework/index.astro",
            "src/pages/business/index.astro",
            "src/pages/docs/index.astro",
            "src/pages/about/index.astro",
            "src/pages/404.astro",
            "src/layouts/BaseLayout.astro",
            "src/components/VariableExplorer.tsx",
            "src/components/AtlasMap.tsx",
            "astro.config.mjs",
            "package.json",
        ]
        for rel in expected:
            self.assertTrue((SITE / rel).exists(), f"missing {rel}")

    def test_no_secrets_or_keys_in_frontend(self):
        pat = re.compile(r"(sk-[A-Za-z0-9]{16,}|AKIA[0-9A-Z]{16}|BEGIN .*PRIVATE KEY|api[_-]?key\s*[:=]\s*['\"][^'\"]+['\"])")
        hits = []
        for path in SITE.rglob("*"):
            if path.is_dir() or "node_modules" in path.parts or "dist" in path.parts:
                continue
            if path.suffix not in {".astro", ".ts", ".tsx", ".js", ".mjs", ".css", ".json"}:
                continue
            text = path.read_text(encoding="utf-8", errors="ignore")
            if pat.search(text):
                hits.append(str(path.relative_to(ROOT)))
        self.assertEqual(hits, [])

    def test_pages_read_from_repo_data(self):
        lib = (SITE / "src" / "lib" / "data.ts").read_text(encoding="utf-8")
        self.assertIn("data/curated/variables.json", lib)
        self.assertIn("data/seed/regions.json", lib)
        self.assertIn("data/examples/signal-example.json", lib)


if __name__ == "__main__":
    unittest.main()
