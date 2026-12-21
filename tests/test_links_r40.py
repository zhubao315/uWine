"""R40 acceptance tests: topic clusters, internal links and the 404 page."""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "apps" / "site" / "src"
CLUSTERS = SITE / "lib" / "clusters.ts"
KNOWLEDGE_INDEX = SITE / "pages" / "knowledge" / "index.astro"
KNOWLEDGE_ARTICLE = SITE / "pages" / "knowledge" / "[id].astro"
NOT_FOUND = SITE / "pages" / "404.astro"
NODE_TEST = ROOT / "apps" / "site" / "tests" / "clusters.test.ts"
DIST = ROOT / "apps" / "site" / "dist"


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


class TestClusterSources(unittest.TestCase):
    def test_files_exist(self):
        for path in (CLUSTERS, KNOWLEDGE_INDEX, KNOWLEDGE_ARTICLE, NOT_FOUND, NODE_TEST):
            self.assertTrue(path.is_file(), path)

    def test_every_real_subcategory_is_mapped(self):
        source = read(CLUSTERS)
        subs = set()
        for path in (ROOT / "data" / "seed" / "knowledge").glob("*.json"):
            data = json.loads(path.read_text(encoding="utf-8"))
            if data.get("subcategory"):
                subs.add(data["subcategory"])
        missing = [s for s in sorted(subs) if f"{s}:" not in source]
        self.assertEqual(missing, [], f"unmapped subcategories: {missing}")

    def test_clusters_do_not_claim_similarity_scores(self):
        source = read(CLUSTERS)
        self.assertIn("不代表内容相似度评分", read(KNOWLEDGE_INDEX))
        self.assertNotRegex(source, r"\bscore\b")

    def test_knowledge_index_renders_clusters(self):
        source = read(KNOWLEDGE_INDEX)
        self.assertIn("buildKnowledgeClusters", source)
        self.assertIn("clusters-heading", source)
        self.assertIn("c.hubHref", source)
        self.assertIn("c.members.map", source)

    def test_article_page_links_back_to_cluster(self):
        source = read(KNOWLEDGE_ARTICLE)
        self.assertIn("clusterOfArticle", source)
        self.assertIn("myCluster.hubHref", source)
        self.assertIn('aria-label="主题集群"', source)


class TestNotFoundPage(unittest.TestCase):
    def setUp(self):
        self.source = read(NOT_FOUND)

    def test_noindex(self):
        self.assertIn("<BaseLayout noindex", self.source)

    def test_recovery_links_cover_all_primary_entries(self):
        for path in ("knowledge/", "atlas/", "radar/", "sommelier/", "me/", "discovery/", "framework/"):
            self.assertIn(f"${{base}}{path}", self.source, path)

    def test_links_are_base_aware_and_not_placeholders(self):
        hrefs = re.findall(r"href=\{`([^`]+)`\}", self.source)
        self.assertTrue(hrefs)
        for href in hrefs:
            self.assertTrue(href.startswith("${base}"), href)
        self.assertNotIn('href="#"', self.source)


class TestBuiltArtifacts(unittest.TestCase):
    def setUp(self):
        if not DIST.exists():
            self.skipTest("site build not present")

    def test_404_has_noindex_and_working_links(self):
        html = (DIST / "404.html").read_text(encoding="utf-8")
        self.assertIn('<meta name="robots" content="noindex,follow">', html)
        hrefs = re.findall(r'href="(/uWine/[^"]*)"', html)
        self.assertTrue(hrefs)
        for href in set(hrefs):
            rel = href[len("/uWine/"):]
            target = DIST / rel
            if href.endswith("/"):
                target = target / "index.html"
            self.assertTrue(target.exists(), f"404 link target missing: {href}")

    def test_knowledge_index_has_cluster_section_with_real_links(self):
        html = (DIST / "knowledge" / "index.html").read_text(encoding="utf-8")
        self.assertIn("主题集群", html)
        self.assertIn("clusters-heading", html)
        self.assertIn("/uWine/knowledge/viticulture/", html)

    def test_article_pages_have_cluster_nav(self):
        pages = sorted((DIST / "knowledge").glob("vt-*/index.html"))[:3]
        self.assertTrue(pages)
        for page in pages:
            html = page.read_text(encoding="utf-8")
            self.assertIn('aria-label="主题集群"', html)
            self.assertRegex(html, r"/uWine/knowledge/(viticulture|winemaking)/")


if __name__ == "__main__":
    unittest.main()
