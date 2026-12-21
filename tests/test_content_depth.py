"""R26 acceptance tests — content depth: honest grape coverage + module depth.

Round 5 of the 2026-12-20 program (docs/audit/ITERATION_PLAN_2026-12-20.md).
Runs before the Astro build in CI, so seed/source checks always run; rendered
checks skip when dist/ is absent and are exercised locally after a build.
"""
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from pipelines import grape_coverage  # noqa: E402

PAGES = ROOT / "apps" / "site" / "src" / "pages"


def read(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8")


def knowledge_articles(category=None):
    arts = [
        json.loads(p.read_text(encoding="utf-8"))
        for p in sorted((ROOT / "data" / "seed" / "knowledge").glob("*.json"))
    ]
    if category:
        arts = [a for a in arts if a.get("category") == category]
    return arts


def body_h2(article):
    body = article.get("body") or ""
    return [line[3:].strip() for line in body.split("\n") if line.startswith("## ")]


TAIL = {"常见误区与科学纠正", "关联知识", "参考资料"}


class GrapeCoverageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.grapes = grape_coverage.load_grapes()
        cls.by_id = {g["id"]: g for g in cls.grapes}
        cls.coverage = grape_coverage.compute_coverage(cls.grapes)

    def test_total_and_color_completeness(self):
        cov = self.coverage
        self.assertEqual(cov["total"], 108)
        self.assertEqual(cov["total"], len(self.grapes))
        self.assertEqual(cov["color"], {"red": 51, "white": 54, "pink": 3})
        self.assertEqual(sum(cov["color"].values()), cov["total"])
        for g in self.grapes:
            self.assertIn(g.get("color"), {"red", "white", "pink"}, g["id"])

    def test_structure_aroma_and_depth_counts(self):
        cov = self.coverage
        self.assertEqual(cov["structure"]["with_any"], 69)
        self.assertEqual(cov["structure"]["acidity"], 62)
        self.assertEqual(cov["structure"]["tannin"], 55)
        self.assertEqual(cov["structure"]["body"], 52)
        self.assertEqual(cov["aroma"]["with_any"], 74)
        self.assertEqual(cov["sensory"], 36)
        self.assertEqual(cov["vivc"], 72)
        self.assertEqual(cov["gaps"]["结构（酸度/单宁/酒体）"], 39)
        self.assertEqual(cov["gaps"]["香气描述"], 34)

    def test_ambiguous_sources_stay_gaps(self):
        """Comparative / disjunctive source phrasing must not be promoted."""
        kerner = self.by_id["kerner"]["flavor"]
        self.assertFalse(kerner.get("acidity"))
        self.assertFalse(kerner.get("tannin"))
        self.assertFalse(kerner.get("body"))
        dolcetto = self.by_id["dolcetto"]["flavor"]
        self.assertFalse(dolcetto.get("acidity"))
        self.assertFalse(dolcetto.get("tannin"))
        self.assertFalse(dolcetto.get("body"))
        marsanne = self.by_id["marsanne"]["flavor"]
        self.assertFalse(marsanne.get("acidity"))
        airén = self.by_id["airén"]["flavor"]
        self.assertEqual(airén.get("aroma"), [])

    def test_explicit_structure_is_preserved(self):
        cab = self.by_id["cabernet-sauvignon"]["flavor"]
        self.assertEqual(cab.get("tannin"), "高")
        self.assertEqual(cab.get("acidity"), "中")
        self.assertEqual(cab.get("body"), "中至重")
        chard = self.by_id["chardonnay"]["flavor"]
        self.assertTrue(chard.get("acidity"))
        self.assertTrue(chard.get("body"))

    def test_report_is_generated_and_current(self):
        expected = grape_coverage.render_report(self.grapes, self.coverage)
        actual = read("docs/knowledge/GRAPE_PROFILE_COVERAGE.md")
        self.assertEqual(actual, expected, "run: python3 pipelines/grape_coverage.py --write")
        self.assertIn("**69/108**", actual)
        self.assertIn("**74/108**", actual)
        self.assertIn("108/108", actual)

    def test_content_standards_documents_gap_policy(self):
        std = read("docs/knowledge/CONTENT_STANDARDS.md")
        self.assertIn("GRAPE_PROFILE_COVERAGE.md", std)
        self.assertIn("来源未载（缺口）", std)
        self.assertIn("test_content_depth.py", std)
        self.assertIn("144 条原理", std)


class GrapePageContracts(unittest.TestCase):
    def test_index_no_longer_claims_24_core_varieties(self):
        src = read("apps/site/src/pages/knowledge/grapes/index.astro")
        self.assertNotIn("24 个核心", src)
        self.assertIn("grapes.length", src)
        self.assertIn("档案覆盖与数据缺口", src)
        self.assertIn("structureCount", src)
        self.assertIn("untiered", src)

    def test_explorer_surfaces_gaps_instead_of_dashes(self):
        src = read("apps/site/src/components/GrapeExplorer.tsx")
        self.assertIn("来源未载", src)
        self.assertIn("hasStructure", src)
        self.assertIn("hasAroma", src)
        self.assertIn("缺口：结构等级未载", src)
        self.assertIn("structure === 'gap'", src)
        self.assertNotIn("g.flavor?.acidity ?? '—'", src)
        self.assertNotIn("g.flavor?.tannin ?? '—'", src)
        self.assertNotIn("g.flavor?.body ?? '—'", src)

    def test_detail_page_guards_radar_and_discloses_gaps(self):
        src = read("apps/site/src/pages/knowledge/grapes/[id].astro")
        self.assertIn("来源未载（缺口）", src)
        self.assertIn("hasSensory", src)
        self.assertIn("recordedSensoryRows", src)
        self.assertEqual(src.count("barPct(row.value)"), 1)
        self.assertIn("gapLabels", src)
        self.assertIn("档案缺口", src)
        self.assertIn("结构等级只收录公开来源明确陈述的等级", src)
        self.assertIn("colorLabel", src)


class ModuleDepthTests(unittest.TestCase):
    def test_articles_carry_principles_references_and_provenance(self):
        arts = knowledge_articles()
        self.assertEqual(len(arts), 24)
        self.assertEqual(
            sum(len(a.get("scientific_principles") or []) for a in arts), 144
        )
        self.assertEqual(sum(len(a.get("references") or []) for a in arts), 127)
        for a in arts:
            self.assertGreaterEqual(
                len(a.get("scientific_principles") or []), 1, a["id"]
            )
            self.assertGreaterEqual(len(a.get("references") or []), 1, a["id"])
        dps = [d for a in arts for d in (a.get("data_points") or [])]
        self.assertEqual(len(dps), 96)
        prov = {}
        for d in dps:
            prov[d.get("provenance")] = prov.get(d.get("provenance"), 0) + 1
        self.assertEqual(prov, {"cited": 74, "institution": 16, "unverified": 6})

    def test_case_chapters_have_nine_regions_plus_synthesis(self):
        for art_id in ("VT-012", "WM-012"):
            art = json.loads(
                (ROOT / "data" / "seed" / "knowledge" / f"{art_id}.json").read_text(
                    encoding="utf-8"
                )
            )
            sections = [h for h in body_h2(art) if h not in TAIL]
            self.assertEqual(len(sections), 10, art_id)
            regions = [h for h in sections if not h.startswith("跨产区比较")]
            self.assertEqual(len(regions), 9, art_id)
            self.assertTrue(any(h.startswith("跨产区比较") for h in sections), art_id)
            for heading in regions:
                self.assertIn("：", heading, f"{art_id}: unexpected case heading {heading}")

    def test_viticulture_index_derives_content_from_articles(self):
        src = read("apps/site/src/pages/knowledge/viticulture/index.astro")
        self.assertIn("scientific_principles", src)
        self.assertIn("VT-012", src)
        self.assertIn("caseSections", src)
        self.assertIn("slugify", src)
        self.assertIn("机制原理速览", src)
        self.assertIn("典型风土案例", src)
        self.assertIn("data_points", src)
        self.assertIn("provenance", src)
        # Old hand-written case blurbs must be gone — cases come from VT-012.
        self.assertNotIn("const caseStudies = [", src)

    def test_winemaking_index_exposes_flows_techniques_and_principles(self):
        src = read("apps/site/src/pages/knowledge/winemaking/index.astro")
        self.assertIn("getWinemaking()", src)
        self.assertIn("flows.map", src)
        self.assertIn("techniques.map", src)
        self.assertIn("t.why", src)
        self.assertIn("t.how", src)
        self.assertIn("t.effect", src)
        self.assertIn("t.risk", src)
        self.assertIn("scientific_principles", src)
        self.assertIn("WM-012", src)
        self.assertIn("caseSections", src)
        self.assertIn("风格路径总览", src)
        self.assertIn("关键技术", src)
        self.assertIn("机制原理速览", src)
        self.assertNotIn("bg-vine/15", src)


class RenderedDepthTests(unittest.TestCase):
    """Post-build checks (skipped in CI before build)."""

    @classmethod
    def setUpClass(cls):
        cls.dist = ROOT / "apps" / "site" / "dist"
        if not cls.dist.exists():
            raise unittest.SkipTest("run npm run build first")

    def html(self, rel: str) -> str:
        return (self.dist / rel).read_text(encoding="utf-8")

    def test_grape_pages_render_gap_language(self):
        index = self.html("knowledge/grapes/index.html")
        self.assertIn("档案覆盖与数据缺口", index)
        self.assertIn("108 个品种档案", index)
        self.assertNotIn("24 个核心品种", index)
        gap_page = self.html("knowledge/grapes/dolcetto/index.html")
        self.assertIn("来源未载（缺口）", gap_page)
        self.assertIn("档案缺口：结构等级", gap_page)
        self.assertNotIn("深层感官数值有来源记录", gap_page)
        full_page = self.html("knowledge/grapes/cabernet-sauvignon/index.html")
        self.assertIn("深层感官雷达", full_page)
        self.assertIn("来源明示，定性描述", full_page)
        self.assertIn("深层感官数值均有来源记录", full_page)

    def test_module_pages_render_depth_sections(self):
        vt = self.html("knowledge/viticulture/index.html")
        self.assertIn("机制原理速览（72 条）", vt)
        self.assertIn("典型风土案例（9 个产区 + 综合洞察）", vt)
        wm = self.html("knowledge/winemaking/index.html")
        self.assertIn("风格路径总览（6 条）", wm)
        self.assertIn("关键技术：机制 · 操作 · 效果 · 风险（15 项）", wm)
        self.assertIn("机制原理速览（72 条）", wm)
        self.assertIn("典型产区酿造案例（9 个产区 + 综合洞察）", wm)

    def test_case_card_anchors_resolve_in_article_pages(self):
        for module_page, art_page in (
            ("knowledge/viticulture/index.html", "knowledge/vt-012/index.html"),
            ("knowledge/winemaking/index.html", "knowledge/wm-012/index.html"),
        ):
            links = set(
                re.findall(r"knowledge/(?:vt|wm)-012/#([^\"'#]+)", self.html(module_page))
            )
            self.assertGreaterEqual(len(links), 10, module_page)
            article = self.html(art_page)
            for slug in links:
                self.assertIn(f'id="{slug}"', article, f"missing anchor #{slug} in {art_page}")


if __name__ == "__main__":
    unittest.main()
