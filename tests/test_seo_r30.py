"""R30 acceptance tests: layout/SEO unification.

Covers the brief's checklist: unified title/description, canonical, sitemap,
robots, Open Graph, JSON-LD and internal links, plus static pages in search.
Behavioural coverage of the URL/schema helpers lives in
apps/site/tests/seo.test.ts; these are source contracts.
"""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "apps" / "site" / "src"
LAYOUT = SITE / "layouts" / "BaseLayout.astro"
SEO_LIB = SITE / "lib" / "seo.ts"
BREADCRUMBS = SITE / "components" / "Breadcrumbs.astro"
SEARCH = SITE / "components" / "SiteSearch.astro"
KNOWLEDGE = SITE / "pages" / "knowledge" / "[id].astro"
GRAPE = SITE / "pages" / "knowledge" / "grapes" / "[id].astro"
ROBOTS = SITE / "pages" / "robots.txt.ts"
NODE_TEST = ROOT / "apps" / "site" / "tests" / "seo.test.ts"


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


class TestSeoSources(unittest.TestCase):
    def setUp(self):
        self.layout = read(LAYOUT)
        self.seo = read(SEO_LIB)

    def test_files_exist(self):
        for path in (LAYOUT, SEO_LIB, BREADCRUMBS, SEARCH, KNOWLEDGE, GRAPE, ROBOTS, NODE_TEST):
            self.assertTrue(path.is_file(), path)

    def test_layout_uses_shared_helpers(self):
        for helper in (
            "canonicalUrl",
            "contentUrl",
            "normalizeBase",
            "normalizeSiteUrl",
            "organizationSchema",
            "webSiteSchema",
            "pageTitle",
        ):
            self.assertIn(helper, self.layout)
        self.assertIn("const canonical = canonicalUrl(Astro.url.pathname, seoCtx);", self.layout)
        self.assertIn("<link rel=\"canonical\" href={canonical} />", self.layout)

    def test_open_graph_and_twitter_metadata_complete(self):
        for tag in (
            "og:type",
            "og:site_name",
            "og:locale",
            "og:title",
            "og:description",
            "og:url",
            "og:image",
            "og:image:alt",
            "twitter:card",
            "twitter:title",
            "twitter:description",
            "twitter:image",
            "twitter:image:alt",
        ):
            self.assertIn(tag, self.layout)
        self.assertIn('name="theme-color"', self.layout)
        # Local licensed hero instead of a hotlinked external thumbnail.
        self.assertIn("images/hero/saint-emilion.jpg", self.layout)
        self.assertNotIn("thumb.wikimedia.org", self.layout)

    def test_robots_meta_is_opt_in(self):
        self.assertIn('{noindex && <meta name="robots" content="noindex,follow" />}', self.layout)

    def test_search_action_targets_real_global_search(self):
        self.assertIn("?q={search_term_string}", self.seo)
        # The query parameter must actually be consumed by the search UI.
        self.assertIn("URLSearchParams(window.location.search).get('q')", read(SEARCH))

    def test_breadcrumbs_use_shared_schema(self):
        breadcrumbs = read(BREADCRUMBS)
        self.assertIn("breadcrumbListSchema", breadcrumbs)
        self.assertIn("application/ld+json", breadcrumbs)

    def test_article_page_emits_article_schema(self):
        page = read(KNOWLEDGE)
        self.assertIn("articleSchema", page)
        self.assertIn('ogType="article"', page)
        self.assertIn("dateModified: article.updated_at", page)

    def test_grape_schema_uses_absolute_term_set_url(self):
        grape = read(GRAPE)
        self.assertIn("definedTermSchema", grape)
        self.assertIn("setUrl: contentUrl('knowledge/grapes/', seoCtx)", grape)

    def test_robots_endpoint_references_sitemap(self):
        robots = read(ROBOTS)
        self.assertIn("Sitemap:", robots)
        self.assertIn("contentUrl('sitemap-index.xml', ctx)", robots)
        self.assertIn("User-agent: *", robots)

    def test_no_fabricated_rich_results(self):
        sources = "\n".join(
            read(p)
            for p in (SEO_LIB, LAYOUT, BREADCRUMBS, KNOWLEDGE, GRAPE)
        )
        for forbidden in (
            "aggregateRating:",
            "reviewRating:",
            "priceCurrency:",
            "'@type': 'Offer'",
            "availability:",
            "'@type': 'Event'",
        ):
            self.assertNotIn(forbidden, sources)

    def test_node_tests_cover_trailing_slash_and_brand(self):
        node = read(NODE_TEST)
        for token in (
            "never doubles the base",
            "pageTitle",
            "query parameter",
            "returns null without items",
            "omits dateModified",
        ):
            self.assertIn(token, node)


if __name__ == "__main__":
    unittest.main()
