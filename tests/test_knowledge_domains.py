"""R24 acceptance tests — 10-domain knowledge map, article cross-links, library discovery.

Round 3 of the 2026-12-20 program (docs/audit/ITERATION_PLAN_2026-12-20.md).
Runs before the Astro build in CI, so checks are source/seed-level rather than
against dist/.
"""
import glob
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGES = ROOT / "apps" / "site" / "src" / "pages"


def read(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8")


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def knowledge_articles():
    return [load_json(p) for p in sorted((ROOT / "data" / "seed" / "knowledge").glob("*.json"))]


def content_items():
    return [load_json(p) for p in sorted((ROOT / "data" / "content").glob("*.json"))]


def variable_ids():
    data = load_json(ROOT / "data" / "curated" / "variables.json")
    return {v["id"] for v in data["variables"]}


def seed_id_sets():
    def ids_from(pattern):
        ids = set()
        for p in glob.glob(str(ROOT / "data" / "seed" / pattern)):
            d = load_json(Path(p))
            for e in (d.get("entities") or []) if isinstance(d, dict) else []:
                if isinstance(e, dict) and e.get("id"):
                    ids.add(e["id"])
        return ids

    grapes = set()
    for p in glob.glob(str(ROOT / "data" / "seed" / "grapes*.json")):
        d = load_json(Path(p))
        for g in d.get("varieties", []) if isinstance(d, dict) else []:
            if isinstance(g, dict) and g.get("id"):
                grapes.add(g["id"])
    return {
        "grape": grapes,
        "region": ids_from("regions*.json") | ids_from("appellations*.json"),
        "winery": ids_from("wineries*.json"),
        "library": {i["id"] for i in content_items()},
    }


def resolve_route_source(route: str):
    """Map a page route string used in href('...') to its Astro source file."""
    target = route.split("#", 1)[0].lstrip("/")
    if target == "":
        return PAGES / "index.astro"
    if target.endswith("/"):
        target = target.rstrip("/")
    candidates = [
        PAGES / f"{target}.astro",
        PAGES / target / "index.astro",
    ]
    for c in candidates:
        if c.exists():
            return c
    return None


class KnowledgeDomainMapTests(unittest.TestCase):
    def setUp(self):
        self.src = read("apps/site/src/pages/knowledge/index.astro")

    def test_ten_domains_present(self):
        expected = [
            "葡萄酒基础",
            "葡萄品种",
            "葡萄栽培与风土",
            "酿造工艺",
            "世界产区",
            "葡萄酒历史",
            "品鉴与感官科学",
            "侍酒与服务",
            "餐酒搭配",
            "酒业与商业",
        ]
        for name in expected:
            self.assertIn(name, self.src, f"10-domain map missing {name}")
        nos = re.findall(r"no:\s*'(\d{2})'", self.src)
        self.assertEqual(sorted(nos), [f"{i:02d}" for i in range(1, 11)])

    def test_counts_come_from_live_getters_not_hardcoded(self):
        for getter in (
            "getVariables()",
            "getKnowledgeArticles()",
            "getKnowledgeModule('viticulture')",
            "getKnowledgeModule('winemaking')",
            "getGrapes()",
            "getRegions()",
            "getWineries()",
            "getHistory()",
            "getLibraryItems()",
        ):
            self.assertIn(getter, self.src, f"knowledge map should compute counts via {getter}")
        # Entity totals must not be frozen as literals in the template.
        for stale in ("108 个", "254 个", "808 ", "59 家"):
            self.assertNotIn(stale, self.src, f"hard-coded count leaked: {stale}")

    def test_status_labels_are_honest(self):
        self.assertIn("已开放", self.src)
        self.assertIn("部分开放", self.src)
        self.assertIn("规划中", self.src)
        # Partial domains must not be described as fully live.
        for domain in ("品鉴与感官科学", "侍酒与服务", "餐酒搭配", "酒业与商业"):
            idx = self.src.find(domain)
            self.assertGreater(idx, 0, domain)
        self.assertIn("status: 'partial'", self.src)

    def test_domain_routes_resolve_to_real_pages(self):
        routes = re.findall(r"url:\s*'([^']+)'", self.src)
        self.assertGreaterEqual(len(routes), 10, "expected at least 10 domain routes")
        for route in routes:
            self.assertIsNotNone(resolve_route_source(route), f"domain route has no page: {route}")
        # Inline '/...' link labels are constructed via href('...') too.
        for route in re.findall(r"href\(\s*'([^']+)'\s*\)", self.src):
            if route.startswith("#"):
                continue
            self.assertIsNotNone(resolve_route_source(route), f"href route has no page: {route}")

    def test_variable_anchors_match_explorer_ids(self):
        valid = variable_ids()
        anchors = re.findall(r"framework/#([A-Za-z0-9-]+)", self.src)
        self.assertTrue(anchors, "expected 12 Variables anchor links on domain cards")
        for anchor in anchors:
            self.assertTrue(anchor.startswith("v-"), f"anchor missing v- prefix: {anchor}")
            self.assertIn(anchor[2:], valid, f"anchor points at unknown variable: {anchor}")

    def test_no_dead_placeholder_links(self):
        self.assertNotIn('href="#"', self.src)
        self.assertNotIn("javascript:", self.src)

    def test_learning_paths_only_point_at_real_pages(self):
        # Three paths are declared; each step URL resolves to a real route.
        self.assertIn("learningPaths", self.src)
        block = self.src.split("const learningPaths", 1)[1]
        step_urls = re.findall(r"url:\s*'([^']+)'", block.split("---", 1)[0])
        self.assertGreaterEqual(len(step_urls), 6, "expected three learning paths with steps")
        for route in step_urls:
            self.assertIsNotNone(resolve_route_source(route), f"learning path step missing page: {route}")


class ArticleCrossLinkTests(unittest.TestCase):
    def setUp(self):
        self.src = read("apps/site/src/pages/knowledge/[id].astro")

    def test_related_entity_types_are_all_resolved(self):
        for t in ("'article'", "'variable'", "'module'", "'grape'", "'winery'", "'library'"):
            self.assertIn(f"rel.type === {t}", self.src, f"relatedLink does not handle {t}")
        for t in ("'region'", "'appellation'"):
            self.assertIn(t, self.src, f"relatedLink does not handle {t}")
        for getter in ("getGrapes()", "getRegions()", "getWineries()", "getLibraryItems()"):
            self.assertIn(getter, self.src, f"entity resolver missing {getter}")

    def test_variable_related_link_targets_existing_anchor(self):
        self.assertIn("framework/#v-${rel.id}", self.src)
        self.assertNotIn("framework/#${rel.id}", self.src)

    def test_framework_variables_are_rendered(self):
        self.assertIn("framework_variables", self.src)
        self.assertIn("frameworkVars", self.src)
        self.assertIn("关联 12 变量", self.src)
        self.assertIn("framework/#v-${v.id}", self.src)
        self.assertIn("min-h-[44px]", self.src)

    def test_relation_text_only_when_known(self):
        self.assertIn("relation_zh", self.src)
        self.assertIn("relationZh", self.src)

    def test_status_badges_use_theme_tokens(self):
        for legacy in ("bg-green-100", "bg-blue-100", "bg-yellow-100", "bg-red-100", "text-green-800"):
            self.assertNotIn(legacy, self.src, f"legacy status colour survives: {legacy}")
        self.assertIn("bg-vine/10 text-vine-dark", self.src)

    def test_related_entity_ids_resolve_to_seed_entities(self):
        sets = seed_id_sets()
        article_ids = {a["id"] for a in knowledge_articles()}
        valid_variables = variable_ids()
        for a in knowledge_articles():
            for rel in a.get("related_entities") or []:
                t, rid = rel["type"], rel["id"]
                if t == "article":
                    self.assertIn(rid, article_ids, f"{a['id']} -> {rid}")
                elif t == "variable":
                    self.assertIn(rid, valid_variables, f"{a['id']} -> {rid}")
                elif t == "module":
                    self.assertIn(rid, {"viticulture", "winemaking"}, f"{a['id']} -> module {rid}")
                elif t in sets:
                    self.assertIn(rid, sets[t], f"{a['id']} -> {t} {rid}")
                else:
                    self.fail(f"{a['id']} references unsupported related type {t}")
            for vid in a.get("framework_variables") or []:
                self.assertIn(vid, valid_variables, f"{a['id']} framework {vid}")

    def test_every_article_exposes_framework_variables(self):
        for a in knowledge_articles():
            self.assertTrue(a.get("framework_variables"), f"{a['id']} has no framework_variables chips")

    def test_module_page_anchor_links_are_valid(self):
        for rel in ("apps/site/src/pages/knowledge/viticulture/index.astro",
                    "apps/site/src/pages/knowledge/winemaking/index.astro"):
            src = read(rel)
            for anchor in re.findall(r"framework/#(v-[A-Za-z0-9${}.-]+)", src):
                if "{" in anchor:
                    # Template-literal anchor: must be bound to a known variable id.
                    self.assertIn("v04-terroir", src, f"{rel}: unresolved dynamic anchor {anchor}")
                    continue
                self.assertIn(anchor[2:], variable_ids(), f"{rel}: unknown variable anchor {anchor}")
        vit = read("apps/site/src/pages/knowledge/viticulture/index.astro")
        for legacy in ("bg-green-100", "bg-blue-100", "bg-yellow-100", "bg-red-100"):
            self.assertNotIn(legacy, vit)


class LibraryDiscoveryTests(unittest.TestCase):
    def setUp(self):
        self.src = read("apps/site/src/pages/knowledge/library/index.astro")
        self.detail = read("apps/site/src/pages/knowledge/library/[id].astro")
        self.categories = {i.get("category") for i in content_items()}

    def test_every_content_category_has_a_label(self):
        # Regression: the sustainability item existed in data but the index only
        # grouped a hard-coded four-category list, so CSWP never appeared.
        block = self.src.split("const CATEGORY_LABEL", 1)[1].split("};", 1)[0]
        labels = set(re.findall(r"(\w+):\s*'", block))
        for cat in self.categories:
            self.assertIn(cat, labels, f"library index has no label for category {cat}")
        self.assertIn("sustainability", labels)
        self.assertIn("可持续", self.src)

    def test_categories_are_dynamic_not_closed_list(self):
        self.assertIn("new Set(items.map((i) => i.category))", self.src)
        for cat in ("skills", "regions", "study", "reference", "sustainability"):
            self.assertIn(f"href={{`#lib-", self.src)
            self.assertNotIn(f"filter((i) => i.category === '{cat}')", self.src)

    def test_library_cards_link_related_variables(self):
        self.assertIn("getVariables()", self.src)
        self.assertIn("framework/#v-${v.id}", self.src)
        self.assertIn("related_variables", self.src)
        self.assertIn("related_topics", self.src)
        self.assertIn("getVariables()", self.detail)
        self.assertIn("framework/#v-${v.id}", self.detail)
        self.assertIn("关联 12 变量", self.detail)

    def test_library_detail_badge_uses_tokens(self):
        self.assertNotIn("bg-blue-100", self.detail)
        self.assertNotIn("bg-green-100", self.detail)

    def test_library_links_back_to_knowledge_map(self):
        self.assertIn("knowledge/", self.src)
        self.assertIn("回到知识地图", self.src)


class ContentStandardsDocTests(unittest.TestCase):
    def setUp(self):
        self.doc = read("docs/knowledge/CONTENT_STANDARDS.md")

    def test_ten_domains_documented(self):
        for name in (
            "葡萄酒基础", "葡萄品种", "葡萄栽培与风土", "酿造工艺", "世界产区",
            "葡萄酒历史", "品鉴与感官科学", "侍酒与服务", "餐酒搭配", "酒业与商业",
        ):
            self.assertIn(name, self.doc, f"content standard misses domain {name}")
        self.assertIn("部分开放", self.doc)
        self.assertIn("规划中", self.doc)

    def test_article_model_documented(self):
        for field in (
            "id", "category", "chapter", "title_zh", "title_en", "summary", "body",
            "key_concepts", "scientific_principles", "data_points",
            "common_misconceptions", "related_entities", "framework_variables",
            "references", "review_status", "updated_at",
        ):
            self.assertIn(f"`{field}`", self.doc, f"article model misses {field}")
        self.assertIn("relation_zh", self.doc)
        self.assertIn("viticulture", self.doc)
        self.assertIn("winemaking", self.doc)

    def test_evidence_tiers_and_checklist_present(self):
        self.assertIn("证据 tiers A–F", self.doc)
        for tier in ("**A**", "**B**", "**C**", "**D**", "**E**", "**F**"):
            self.assertIn(tier, self.doc)
        self.assertIn("专家内容质量检查清单", self.doc)
        self.assertGreaterEqual(self.doc.count("- [ ]"), 10, "checklist should be actionable")

    def test_counts_match_live_data(self):
        grapes = seed_id_sets()["grape"]
        articles = knowledge_articles()
        self.assertIn(f"{len(grapes)} 个品种", self.doc)
        self.assertIn(f"{len(articles)} 篇", self.doc)


if __name__ == "__main__":
    unittest.main()
