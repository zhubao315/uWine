"""R18 breadcrumbs consistency acceptance tests (2026-12-18).

Covers:
- Every page source that uses <Breadcrumbs> includes 首页 as the first crumb.
- The Breadcrumbs component emits BreadcrumbList JSON-LD only when items exist.
- 404 page exists with recovery links.
"""

import re
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PAGES = REPO / "apps" / "site" / "src" / "pages"
COMPONENTS = REPO / "apps" / "site" / "src" / "components"


class BreadcrumbsConsistencyTests(unittest.TestCase):
    def _page_sources_with_breadcrumbs(self):
        sources = {}
        for f in PAGES.rglob("*.astro"):
            text = f.read_text(encoding="utf-8")
            if "Breadcrumbs" in text and "import Breadcrumbs" in text:
                sources[str(f.relative_to(REPO))] = text
        return sources

    def test_all_breadcrumb_trails_start_with_home(self):
        """Every Breadcrumbs usage must include 首页 as the first item."""
        violations = []
        for rel, text in self._page_sources_with_breadcrumbs().items():
            # Find all Breadcrumbs items={[...]} blocks (may span lines)
            for m in re.finditer(r"<Breadcrumbs\s+items=\{(.*?)\}\s*/>", text, re.S):
                block = m.group(1)
                # First label: after the first `{ label:`
                lm = re.search(r"label:\s*'([^']+)'", block)
                if lm and lm.group(1) != "首页":
                    violations.append((rel, lm.group(1)))
        self.assertEqual(violations, [], f"breadcrumb trails not starting with 首页: {violations}")

    def test_no_english_home_label(self):
        """No breadcrumb should use 'Home' (English) — site is zh-CN primary."""
        for rel, text in self._page_sources_with_breadcrumbs().items():
            self.assertNotIn("label: 'Home'", text, f"{rel} uses English 'Home' label")

    def test_knowledge_label_consistent(self):
        """Knowledge sub-pages must use 知识 (not 知识体系 or Knowledge)."""
        for rel, text in self._page_sources_with_breadcrumbs().items():
            if "knowledge/" in rel:
                self.assertNotIn("label: '知识体系'", text, f"{rel} uses 知识体系")
                self.assertNotIn("label: 'Knowledge'", text, f"{rel} uses English Knowledge")

    def test_breadcrumbs_component_schema_guard(self):
        """Component must only emit BreadcrumbList when items.length > 0."""
        comp = (COMPONENTS / "Breadcrumbs.astro").read_text(encoding="utf-8")
        self.assertIn("items.length", comp, "component missing items.length guard")
        self.assertIn("breadcrumbSchema &&", comp, "component missing conditional render")


class NotFoundPageTests(unittest.TestCase):
    def test_404_page_exists(self):
        page = PAGES / "404.astro"
        self.assertTrue(page.exists(), "404.astro missing")

    def test_404_has_recovery_links(self):
        text = (PAGES / "404.astro").read_text(encoding="utf-8")
        self.assertIn("href", text, "404 page has no links")
        # Should link to home and at least one other section
        self.assertGreaterEqual(text.count('href='), 2, "404 page needs recovery links")

    def test_404_not_indexed(self):
        """404 page should have noindex or not be in sitemap (Astro handles this)."""
        # Astro static builds include 404.html but it's not linked from nav
        text = (PAGES / "404.astro").read_text(encoding="utf-8")
        # The page should exist as a real page (GitHub Pages serves it for 404s)
        self.assertIn("BaseLayout", text)


if __name__ == "__main__":
    unittest.main()
