"""R32 acceptance tests: cross-module relations + relation coverage report.

The graph is derived only from stored data. These tests pin the seed counts,
prove every stored reference resolves (or is reported as dangling), and keep
the committed report in sync with the data.
"""
import json
import unittest
from pathlib import Path

from pipelines import relation_report as rr

ROOT = Path(__file__).resolve().parents[1]
RELATED_TS = ROOT / "apps" / "site" / "src" / "lib" / "related.ts"
KNOWLEDGE_PAGE = ROOT / "apps" / "site" / "src" / "pages" / "knowledge" / "[id].astro"


class TestRelationGraph(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.graph = rr.load_graph()
        cls.report = rr.build_report(cls.graph)

    def test_seed_node_counts(self):
        counts = self.report["node_counts"]
        self.assertEqual(counts["grape"], 108)
        self.assertEqual(counts["region"], 280)
        self.assertEqual(counts["winery"], 121)
        self.assertEqual(counts["article"], 24)
        self.assertEqual(counts["variable"], 12)
        self.assertGreater(counts["intel"], 0)

    def test_every_edge_target_resolves(self):
        self.assertEqual(self.report["dangling_count"], 0, self.report["dangling_edges"][:5])
        self.assertEqual(self.report["resolved_edges"], self.report["total_edges"])

    def test_edges_are_deduplicated(self):
        edges = rr.build_edges(self.graph)
        keys = [(e["source_type"], e["source_id"], e["target_type"], e["target_id"]) for e in edges]
        self.assertEqual(len(keys), len(set(keys)))
        self.assertEqual(len(keys), self.report["total_edges"])

    def test_relation_counts_match_edges(self):
        counts = self.report["edge_counts"]
        self.assertEqual(sum(counts.values()), self.report["total_edges"])
        self.assertEqual(counts["grape-typical-region"], 226)
        self.assertEqual(counts["winery-located-in"], 121)

    def test_cross_module_matrix_is_symmetric(self):
        matrix = self.report["cross_module_matrix"]
        for a in rr.MODULES:
            self.assertEqual(matrix[a][a], 0)
            for b in rr.MODULES:
                self.assertEqual(matrix[a][b], matrix[b][a], (a, b))

    def test_every_grape_connects_to_a_region(self):
        cov = self.report["coverage"]["grape_with_region"]
        self.assertEqual(cov["connected"], cov["total"])

    def test_intel_entity_references_resolve_or_are_counted(self):
        stats = self.report["intel_entities"]
        self.assertEqual(stats["total"], stats["resolved"] + stats["unresolved"])

    def test_article_relations_only_point_into_the_five_modules(self):
        for target in self.report["article_targets"]:
            self.assertIn(target, set(rr.MODULES) | {"variable", "module", "library"})

    def test_orphans_are_reported_not_hidden(self):
        counts = self.report["orphan_counts"]
        for module in ("grape", "region", "winery", "article", "intel"):
            self.assertIn(module, counts)
        region_ids = {r["id"] for r in self.graph["regions"]}
        self.assertTrue(set(self.report["orphans"]["region"]) <= region_ids)

    def test_committed_report_is_current(self):
        self.assertEqual(rr.main(["--check"]), 0)

    def test_report_is_honest_about_scope(self):
        text = rr.REPORT_PATH.read_text(encoding="utf-8")
        for phrase in ("不含网络请求", "不做静默丢弃", "正文相似度推断不计入", "已知缺口"):
            self.assertIn(phrase, text)
        self.assertRegex(text, r"\| \*\*合计（去重）\*\* \| \*\*\d+\*\* \|")
        self.assertIn("可解析到已知节点", text)


class TestCrossModuleUi(unittest.TestCase):
    def test_indirect_relations_are_labelled(self):
        source = RELATED_TS.read_text(encoding="utf-8")
        self.assertIn("位于典型产区", source)
        self.assertIn("母产区典型品种", source)

    def test_knowledge_page_resolves_winery_and_slash_urls(self):
        source = KNOWLEDGE_PAGE.read_text(encoding="utf-8")
        self.assertIn("rel.type === 'winery'", source)
        self.assertIn("href(`knowledge/${rel.id.toLowerCase()}/`)", source)


if __name__ == "__main__":
    unittest.main()
