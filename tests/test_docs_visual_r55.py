"""R55 acceptance tests: industry ecosystem and system/data-flow diagrams."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "apps" / "site" / "src"
VISUALS = SITE / "components" / "visuals"
ECOSYSTEM = VISUALS / "IndustryEcosystem.astro"
ARCHITECTURE = VISUALS / "SystemArchitecture.astro"
FLOW = VISUALS / "DataFlow.astro"
BUSINESS = SITE / "pages" / "business" / "index.astro"
DOCS = SITE / "pages" / "docs" / "index.astro"
DIST = ROOT / "apps" / "site" / "dist"


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


class TestDiagramSources(unittest.TestCase):
    def setUp(self):
        self.eco = read(ECOSYSTEM)
        self.arch = read(ARCHITECTURE)
        self.flow = read(FLOW)

    def test_files_exist(self):
        for path in (ECOSYSTEM, ARCHITECTURE, FLOW, BUSINESS, DOCS):
            self.assertTrue(path.is_file(), path)

    def test_each_diagram_is_an_accessible_figure(self):
        for source, prefix in ((self.eco, "ecosystem"), (self.arch, "arch"), (self.flow, "flow")):
            self.assertIn('role="img"', source)
            self.assertIn(f'aria-labelledby="{prefix}-title {prefix}-desc"', source)
            self.assertIn(f'id="{prefix}-title"', source)
            self.assertIn(f'id="{prefix}-desc"', source)

    def test_no_raster_or_external_assets(self):
        for source in (self.eco, self.arch, self.flow):
            self.assertNotIn("<img", source)
            self.assertNotIn("<image", source)
            self.assertNotRegex(source, r"https?://")
            self.assertNotRegex(source, r"#[0-9a-fA-F]{3,6}\b")
            self.assertIn("rgb(var(--c-", source)

    def test_ecosystem_chain_is_the_agreed_concept(self):
        chain = ["葡萄种植", "葡萄酒生产", "酒庄与品牌", "贸易与分销", "餐厅与零售", "消费者"]
        positions = [self.eco.index(f"zh: '{name}'") for name in chain]
        self.assertEqual(positions, sorted(positions))
        for item in ("专业教育", "行业研究", "产区组织", "技术服务"):
            self.assertIn(f"'{item}'", self.eco)
        self.assertIn("不含任何公司、规模或份额数据", self.eco)

    def test_no_fabricated_business_metrics_or_logos(self):
        for source in (self.eco,):
            self.assertNotRegex(source, r"\d+\s*[%％]")
            self.assertNotRegex(source, r"[¥$€]\s*\d")
            for brand in ("拉菲", "罗曼尼", "奔富", "张裕"):
                self.assertNotIn(brand, source)

    def test_architecture_reflects_the_real_repo(self):
        for real in ("pipelines/", "schemas/", "data/sources/registry.yaml", "apps/site/src/pages", "localStorage"):
            self.assertIn(real, self.arch)
        self.assertIn("无后端 No backend", self.arch)
        self.assertNotIn("微服务", self.arch)
        self.assertNotIn("Kubernetes", self.arch)

    def test_data_flow_module_paths_really_exist(self):
        mono = re.findall(r"mono: '([^']+)'", self.flow)
        self.assertTrue(mono)
        def resolves(path: str) -> bool:
            candidates = [path, f"pipelines/{path}", f"data/{path}", f"apps/site/{path}"]
            return any((ROOT / c).exists() for c in candidates)

        for entry in mono:
            for part in entry.split(" · "):
                clean = part.strip().split(" ")[0].rstrip("/")
                if not clean or clean in {"dist", "search-index.json"}:
                    continue
                self.assertTrue(resolves(clean), f"diagram claims a missing path: {clean}")
        self.assertIn("S1 线索 ≠ 已核验事实", self.flow)

    def test_pages_render_diagrams(self):
        business = read(BUSINESS)
        docs = read(DOCS)
        self.assertIn("<IndustryEcosystem />", business)
        self.assertIn("<SystemArchitecture />", docs)
        self.assertIn("<DataFlow />", docs)


class TestBuiltPages(unittest.TestCase):
    def setUp(self):
        if not DIST.exists():
            self.skipTest("site build not present")

    def test_business_page_has_ecosystem(self):
        html = (DIST / "business" / "index.html").read_text(encoding="utf-8")
        self.assertIn("data-industry-ecosystem", html)
        self.assertIn("葡萄酒产业生态图", html)

    def test_docs_page_has_architecture_and_flow(self):
        html = (DIST / "docs" / "index.html").read_text(encoding="utf-8")
        self.assertIn("data-system-architecture", html)
        self.assertIn("data-data-flow", html)
        self.assertIn("uWine 系统架构", html)
        self.assertIn("uWine 数据流", html)


if __name__ == "__main__":
    unittest.main()
