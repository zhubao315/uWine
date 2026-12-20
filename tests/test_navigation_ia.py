"""Task-oriented navigation & IA contract (2026-12-20, R22).

Pins the V1.0 IA:
- Primary nav follows user tasks: 首页 / 学葡萄酒 / 探索产区 / 行业情报 / AI 侍酒师 / 我的酒窖.
- 12 Variables (framework/) and Docs (docs/) are NOT top-level primary items;
  they remain reachable via footer / Learn / My Cellar.
- Every nav destination resolves to an existing Astro page source.
- Mobile bottom nav exposes all six destinations with accessible names.
- Search index carries static entries for all six primary destinations.
"""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "apps" / "site"
SRC = SITE / "src"
BASE = (SRC / "layouts" / "BaseLayout.astro").read_text(encoding="utf-8")
MOBILE = (SRC / "components" / "MobileNav.astro").read_text(encoding="utf-8")
SEARCH = (SRC / "pages" / "search-index.json.ts").read_text(encoding="utf-8")

EXPECTED_NAV = ["首页", "学葡萄酒", "探索产区", "行业情报", "AI 侍酒师", "我的酒窖"]
PRIMARY_PATHS = ["", "knowledge/", "atlas/", "radar/", "sommelier/", "me/"]


def _nav_block() -> str:
    m = re.search(r"const nav = \[(.*?)\n\];", BASE, re.S)
    assert m, "BaseLayout nav array not found"
    return m.group(1)


class NavigationIATests(unittest.TestCase):
    def test_primary_nav_labels_and_order(self):
        block = _nav_block()
        labels = re.findall(r"^  \{ label: '([^']+)', path:", block, re.M)
        self.assertEqual(labels, EXPECTED_NAV)

    def test_12_variables_and_docs_not_in_primary_nav(self):
        block = _nav_block()
        self.assertNotIn("framework/", block, "12 Variables must not be a primary nav item")
        self.assertNotIn("docs/", block, "Docs must not be a primary nav item")
        self.assertNotIn("12 变量", block)
        self.assertNotIn("开发者文档", block)

    def test_footer_keeps_methodology_and_docs_reachable(self):
        footer = BASE.split("<footer", 1)[1] if "<footer" in BASE else BASE
        for path in ("framework/", "docs/", "about/", "business/", "discovery/", "knowledge/library/"):
            self.assertIn(f"href('{path}')", footer, f"footer missing link to {path}")

    def test_every_nav_destination_exists(self):
        block = _nav_block()
        paths = re.findall(r"path:\s*'([^']*)'", block)
        self.assertTrue(paths, "no nav paths parsed")
        for p in paths:
            if p == "":
                target = SRC / "pages" / "index.astro"
            elif p.endswith("/"):
                target = SRC / "pages" / p / "index.astro"
            else:
                target = SRC / "pages" / f"{p}.astro"
            self.assertTrue(target.exists(), f"nav path {p!r} → missing {target.relative_to(ROOT)}")

    def test_mobile_nav_has_six_accessible_destinations(self):
        self.assertIn("grid-cols-6", MOBILE)
        for path in ("knowledge/", "atlas/", "radar/", "sommelier/", "me/"):
            self.assertIn(f"path: '{path}'", MOBILE, f"mobile nav missing {path}")
        for name in EXPECTED_NAV[1:]:
            self.assertIn(f"name: '{name}'", MOBILE, f"mobile nav accessible name missing {name}")
        self.assertIn('aria-label="移动端导航"', MOBILE)
        self.assertIn("aria-current", MOBILE)

    def test_header_landmarks_and_skip_link(self):
        self.assertIn('aria-label="主导航"', BASE)
        self.assertIn('href="#main-content"', BASE)
        self.assertIn('id="main-content"', BASE)

    def test_search_index_includes_primary_destinations(self):
        for path in PRIMARY_PATHS:
            self.assertIn(f"'{path}'", SEARCH, f"search index missing primary path {path}")
        self.assertIn("type: '页面'", SEARCH)

    def test_no_dead_href_hash_in_layout(self):
        self.assertNotIn('href="#"', BASE)
        self.assertNotIn('href="#"', MOBILE)


if __name__ == "__main__":
    unittest.main()
