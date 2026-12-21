"""R27 acceptance tests — Atlas profile template, honest gaps, map fallback.

Round 6 of the 2026-12-20 program (docs/audit/ITERATION_PLAN_2026-12-20.md).

Seed/source assertions always run (before the Astro build in CI). Rendered
checks run only when apps/site/dist exists (locally after `SITE_BASE=/uWine
npm run build`).
"""
import html
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SEED = ROOT / "data" / "seed"
PAGES = ROOT / "apps" / "site" / "src" / "pages"

REGION_FILES = [
    "regions.json",
    "regions-more.json",
    "regions-jumilla.json",
]
APPELLATION_FILES = sorted(p.name for p in SEED.glob("appellations-*.json"))
WINERY_FILES = sorted({p.name for p in SEED.glob("wineries*.json")})
ATLAS_FIELD_KEYS = ["geo", "climate", "soil", "grapes", "wineries", "sources", "precision"]


def read(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8")


def _entities(name: str) -> list:
    data = json.loads((SEED / name).read_text(encoding="utf-8"))
    if isinstance(data, dict):
        return data.get("entities", [])
    return data


def load_regions() -> list:
    entities = []
    for name in REGION_FILES + APPELLATION_FILES:
        entities.extend(_entities(name))
    ext = json.loads((SEED / "regions-terroir-ext.json").read_text(encoding="utf-8"))
    for entity in entities:
        extra = ext.get(entity["id"], {}).get("terroir")
        if extra:
            attrs = entity.setdefault("attributes", {})
            attrs["terroir"] = extra
    return entities


def load_wineries() -> list:
    merged = {}
    for name in WINERY_FILES:
        for entity in _entities(name):
            merged[entity["id"]] = entity
    return list(merged.values())


def descendants(country_id: str, regions: list) -> tuple:
    """Main regions reachable from the country, plus appellations parented to them."""
    main_regions = [r for r in regions if r["entity_type"] == "region" and country_id in (r.get("parent_ids") or [])]
    main_ids = {r["id"] for r in main_regions}
    appellations = [
        r
        for r in regions
        if r["entity_type"] == "appellation" and any(p in main_ids for p in (r.get("parent_ids") or []))
    ]
    return main_regions, appellations


def visible_text(page: str) -> str:
    body = re.sub(r"<script.*?</script>|<style.*?</style>", "", page, flags=re.S)
    body = re.sub(r"<[^>]+>", " ", body)
    return re.sub(r"\s+", " ", html.unescape(body))


class AtlasSeedTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.regions = load_regions()
        cls.wineries = load_wineries()
        cls.by_id = {e["id"]: e for e in cls.regions + cls.wineries}

    def test_entity_counts_and_uniqueness(self):
        types = {}
        for e in self.regions + self.wineries:
            types[e["entity_type"]] = types.get(e["entity_type"], 0) + 1
        self.assertEqual(types, {"region": 122, "appellation": 132, "country": 26, "winery": 108})
        self.assertEqual(len(self.by_id), 388, "entity ids must be unique across seed files")

    def test_every_entity_has_a_centroid(self):
        for e in self.regions + self.wineries:
            centroid = (e.get("attributes") or {}).get("centroid")
            self.assertIsInstance(centroid, list, f"{e['id']} missing centroid")
            self.assertEqual(len(centroid), 2)
            lon, lat = centroid
            self.assertTrue(-180 <= lon <= 180 and -90 <= lat <= 90, f"{e['id']} bad centroid")

    def test_regions_and_appellations_have_all_four_terroir_dimensions(self):
        for e in self.regions:
            if e["entity_type"] not in ("region", "appellation"):
                continue
            terroir = (e.get("attributes") or {}).get("terroir") or {}
            for key in ("climate", "soil", "terrain", "human"):
                self.assertTrue((terroir.get(key) or "").strip(), f"{e['id']} missing terroir.{key}")

    def test_terroir_extension_fills_the_four_head_appellations(self):
        ext = json.loads((SEED / "regions-terroir-ext.json").read_text(encoding="utf-8"))
        for app_id in ("appellation-barolo", "appellation-chianti-classico", "appellation-medoc", "appellation-rioja-alavesa"):
            self.assertIn(app_id, ext)
            self.assertEqual(len(ext[app_id].get("terroir", {})), 4)
            self.assertEqual(self.by_id[app_id]["attributes"]["terroir"], ext[app_id]["terroir"])
        barolo = self.by_id["appellation-barolo"]["attributes"]["terroir"]
        self.assertIn("待核", barolo["soil"], "caveated source must stay pending, not recorded")
        chianti = self.by_id["appellation-chianti-classico"]["attributes"]["terroir"]
        self.assertIn("未列明", chianti["climate"])
        self.assertIn("未列明", chianti["soil"])

    def test_countries_have_no_fabricated_national_terroir(self):
        for e in self.regions:
            if e["entity_type"] != "country":
                continue
            attrs = e.get("attributes") or {}
            self.assertFalse(attrs.get("terroir"), f"{e['id']} should not invent national terroir")
            self.assertTrue(e.get("source_ids"), f"{e['id']} missing sources")

    def test_winery_parents_resolve_and_winery_verification_is_pending(self):
        for w in self.wineries:
            parents = [p for p in (w.get("parent_ids") or []) if p in self.by_id]
            self.assertTrue(parents, f"{w['id']} has no resolvable parent")
            self.assertEqual(w.get("verification_status"), "pending", w["id"])
        # A winery coordinate may be marked verified only when it comes from a
        # real coordinate source (never a manual approximation) and names it.
        for w in self.wineries:
            attrs = w.get("attributes") or {}
            ver = attrs.get("verification") or {}
            coord = ver.get("coordinates") or {}
            if coord.get("status") == "verified":
                self.assertFalse(str(attrs.get("centroid_source", "")).startswith("manual-approx"), w["id"])
                self.assertTrue(coord.get("source"), w["id"])

    def test_coordinate_verification_counts(self):
        verified = 0
        for e in self.regions:
            ver = ((e.get("attributes") or {}).get("verification") or {}).get("coordinates") or {}
            if ver.get("status") == "verified":
                verified += 1
        self.assertEqual(verified, 157)
        countries = [e for e in self.regions if e["entity_type"] == "country"]
        for c in countries:
            self.assertEqual((c.get("attributes") or {}).get("verification"), None, f"{c['id']} should stay unverified")
            self.assertEqual((c.get("attributes") or {}).get("centroid_source"), "manual-approx")


class AtlasSourceContractTests(unittest.TestCase):
    def test_profile_library_has_seven_fields_and_three_statuses(self):
        src = read("apps/site/src/lib/atlas.ts")
        for key in ATLAS_FIELD_KEYS:
            self.assertIn(f"'{key}'", src, f"missing field {key}")
        for label in ("地理坐标", "气候", "土壤", "主要品种", "酒庄", "数据来源", "精度与核验"):
            self.assertIn(label, src)
        for label in ("已载", "含待核", "缺口"):
            self.assertIn(label, src)
        self.assertIn("来源未载（缺口）", src)
        self.assertIn("classifyAtlasText", src)
        self.assertIn("buildAtlasProfile", src)
        self.assertIn("buildAtlasCoverage", src)
        self.assertIn("atlasTerroirRows", src)
        self.assertIn("非国家级完整品种清单", src)
        self.assertIn("不代表该产区没有酒庄", src)

    def test_profile_summary_component_uses_shared_status_tokens(self):
        src = read("apps/site/src/components/AtlasProfileSummary.astro")
        self.assertIn("ATLAS_STATUS_CHIP", src)
        self.assertIn("ATLAS_STATUS_LABELS", src)
        self.assertIn("data-atlas-profile", src)
        self.assertIn("data-atlas-field={field.key}", src)
        self.assertIn("sourceLine", src)

    def test_detail_page_wires_profile_terroir_and_map_base(self):
        src = read("apps/site/src/pages/atlas/[id].astro")
        self.assertIn("AtlasProfileSummary", src)
        self.assertIn("buildAtlasProfile", src)
        self.assertIn("atlasTerroirRows", src)
        self.assertIn("ATLAS_STATUS_CHIP", src)
        self.assertIn("<AtlasProfileSummary profile={profile} heading={profileHeading} />", src)
        self.assertIn("base={base}", src)
        self.assertIn("countries={mapCountries}", src)
        self.assertIn("focusId={entity.id}", src)
        self.assertIn("<noscript>", src)
        # no raw palette/hex chip classes left in the Atlas pages
        self.assertNotIn("bg-rose-", src)
        self.assertNotIn("text-[#", src)
        # terroir cards render all four dimensions, including gap placeholders
        self.assertIn("terroirRows.map", src)
        self.assertIn("ATLAS_STATUS_LABELS[row.status]", src)

    def test_country_page_aggregates_descendants_honestly(self):
        src = read("apps/site/src/pages/atlas/country/[id].astro")
        self.assertIn("AtlasProfileSummary", src)
        self.assertIn("scopeWineries", src)
        self.assertIn("appellations", src)
        self.assertIn("descendantRegions", src)
        self.assertIn("非国家级完整品种清单", src)
        self.assertIn("国家层面仅作概览", src)
        self.assertIn("酒庄收录：<strong>暂无（缺口）</strong>", src)
        self.assertNotIn("countryWineries", src)
        self.assertNotIn("bg-rose-", src)
        self.assertNotIn("text-[#", src)

    def test_atlas_index_shows_coverage_winery_layer_and_noscript(self):
        src = read("apps/site/src/pages/atlas/index.astro")
        self.assertIn("getWineries", src)
        self.assertIn("buildAtlasCoverage", src)
        self.assertIn("产区和酒庄档案字段完整度", src)
        self.assertIn("wineriesLite", src)
        self.assertIn("wineries={wineriesLite}", src)
        self.assertIn("base={base}", src)
        self.assertIn("<noscript>", src)
        self.assertIn("ATLAS_STATUS_LABELS", src)

    def test_atlas_map_fallback_retry_timeout_and_base_contracts(self):
        src = read("apps/site/src/components/AtlasMap.tsx")
        self.assertIn("base?: string", src)
        self.assertIn("normalizeBase", src)
        self.assertIn("entityUrl", src)
        self.assertIn("function popupHtml(r: RegionEntity, rich: boolean, base: string)", src)
        self.assertIn("function wineryPopupHtml(w: RegionEntity, base: string)", src)
        self.assertIn("loadTimer = window.setTimeout(fail, 12000)", src)
        # retry must reload: a rejected dynamic import stays cached per document
        self.assertIn("window.location.reload()", src)
        self.assertIn("navigator.onLine === false", src)
        self.assertIn("重试加载地图", src)
        self.assertIn("已核验", src)
        self.assertIn("待复核", src)
        self.assertIn("酒庄样板", src)
        self.assertIn("wineries={wineriesLite}", read("apps/site/src/pages/atlas/index.astro"))
        # old hard-coded relative link bug: `${r.id}/` in the fallback list
        self.assertNotIn("href={`${r.id}/`}", src)
        # timeout must target the watchdog, not the browser's generic timer
        self.assertIn("window.setTimeout(fail, 12000)", src)
        # the mobile height is responsive rather than a fixed 520px box
        self.assertIn("h-[380px]", src)
        self.assertIn("sm:h-[520px]", src)


class RenderedAtlasTests(unittest.TestCase):
    """Post-build checks (skipped in CI before build)."""

    @classmethod
    def setUpClass(cls):
        cls.dist = ROOT / "apps" / "site" / "dist"
        if not cls.dist.exists():
            raise unittest.SkipTest("run npm run build first")
        cls.regions = load_regions()
        cls.wineries = load_wineries()

    def html(self, rel: str) -> str:
        return (self.dist / rel).read_text(encoding="utf-8")

    def test_all_atlas_detail_pages_render_the_seven_field_profile(self):
        detail_pages = []
        for e in self.regions:
            if e["entity_type"] == "country":
                detail_pages.append(self.dist / "atlas" / "country" / e["id"] / "index.html")
            else:
                detail_pages.append(self.dist / "atlas" / e["id"] / "index.html")
        for w in self.wineries:
            detail_pages.append(self.dist / "atlas" / w["id"] / "index.html")
        self.assertEqual(len(detail_pages), 388)
        for page in detail_pages:
            self.assertTrue(page.exists(), f"missing built page {page}")
            text = page.read_text(encoding="utf-8")
            self.assertIn("data-atlas-profile", text, str(page))
            self.assertEqual(text.count('data-atlas-field="'), 7, str(page))
            plain = visible_text(text)
            self.assertNotRegex(plain, r"\bundefined\b|\bNaN\b", str(page))
            for key in ATLAS_FIELD_KEYS:
                self.assertIn(f'data-atlas-field="{key}"', text, f"{page} missing {key}")

    def test_index_has_live_coverage_and_wired_map_island(self):
        page = self.html("atlas/index.html")
        plain = visible_text(page)
        self.assertIn("388 个实体：122 产区 · 132 法定产区 · 26 国家 · 108 酒庄", plain)
        self.assertIn("产区和酒庄档案字段完整度", plain)
        self.assertIn("地图交互需要 JavaScript", page)
        island = re.search(r'<astro-island[^>]*props="([^"]*)"', page)
        self.assertIsNotNone(island, "AtlasMap island missing")
        props = json.loads(html.unescape(island.group(1)))
        self.assertEqual(len(props["regions"][1]), 254)
        self.assertEqual(len(props["countries"][1]), 26)
        self.assertEqual(len(props["wineries"][1]), 108)
        self.assertTrue(props["base"][1].endswith("/"), "base prop must be an absolute site base")

    def test_region_and_appellation_pages_show_statuses_and_gaps(self):
        burgundy = self.html("atlas/region-burgundy/index.html")
        plain = visible_text(burgundy)
        self.assertIn("产区档案字段", plain)
        self.assertIn("纬度 47.0581° · 经度 4.8644°", plain)
        self.assertIn("暂未收录酒庄（缺口）", plain)
        self.assertIn("知识库品种档案关联 2 个", plain)
        self.assertEqual(burgundy.count("data-terroir-field="), 4)

        barolo = self.html("atlas/appellation-barolo/index.html")
        soil = re.search(r'data-terroir-field="soil".*?</article>', barolo, re.S)
        self.assertIsNotNone(soil)
        self.assertIn("含待核", soil.group(0))
        self.assertIn("待核", soil.group(0))
        self.assertIn("法定产区档案字段", visible_text(barolo))

        chianti = self.html("atlas/appellation-chianti-classico/index.html")
        for dim in ("climate", "soil"):
            card = re.search(rf'data-terroir-field="{dim}".*?</article>', chianti, re.S)
            self.assertIsNotNone(card, dim)
            self.assertIn("含待核", card.group(0), dim)

    def test_winery_gap_page_is_explicit(self):
        page = self.html("atlas/winery-delampa/index.html")
        plain = visible_text(page)
        self.assertIn("酒庄档案字段", plain)
        self.assertIn("已载 2 · 含待核 2 · 缺口 3", plain)
        self.assertIn("所属上级：胡米亚", plain)
        self.assertIn("来源未载（缺口）", plain)
        self.assertIn("酒庄档案未载品种", plain)
        self.assertNotRegex(plain, r"\bundefined\b|\bNaN\b")

    def test_country_pages_aggregate_descendants_without_fabricating(self):
        countries = [e for e in self.regions if e["entity_type"] == "country"]
        self.assertEqual(len(countries), 26)
        for country in countries:
            page = self.html(f"atlas/country/{country['id']}/index.html")
            plain = visible_text(page)
            main_regions, appellations = descendants(country["id"], self.regions)
            scope_ids = {country["id"]} | {r["id"] for r in main_regions} | {r["id"] for r in appellations}
            scope_wineries = [
                w for w in self.wineries if any(p in scope_ids for p in (w.get("parent_ids") or []))
            ]
            self.assertIn(f"本站收录该国 {len(main_regions)} 个大产区", plain, country["id"])
            self.assertIn(f"{len(appellations)} 个法定产区", plain, country["id"])
            self.assertIn("国家档案字段", plain, country["id"])
            self.assertEqual(page.count('data-atlas-field="'), 7, country["id"])
            if appellations:
                self.assertIn(f"法定产区（{len(appellations)}）", plain, country["id"])
            if scope_wineries:
                self.assertIn(f"酒庄（含下属产区，{len(scope_wineries)}）", plain, country["id"])
            else:
                self.assertIn("酒庄收录：", plain, country["id"])
                self.assertIn("暂无（缺口）", plain, country["id"])
                self.assertIn("暂未收录酒庄（缺口）", plain, country["id"])
            if main_regions or appellations:
                self.assertIn("下属产区品种聚合", plain, country["id"])

        france = visible_text(self.html("atlas/country/country-france/index.html"))
        main_regions, appellations = descendants("country-france", self.regions)
        self.assertIn(f"由 {len(main_regions) + len(appellations)} 个下属产区档案聚合", france)
        self.assertIn("非国家级完整品种清单", france)
        italy = visible_text(self.html("atlas/country/country-italy/index.html"))
        _, italy_apps = descendants("country-italy", self.regions)
        self.assertIn(f"法定产区（{len(italy_apps)}）", italy)
        self.assertGreater(len(italy_apps), 0)

    def test_atlas_pages_have_no_legacy_palette_chip_or_internal_hash_links(self):
        for page in (self.dist / "atlas").rglob("index.html"):
            text = page.read_text(encoding="utf-8")
            self.assertNotIn("bg-rose-200", text, str(page))
            self.assertNotIn('href="#"', text, str(page))


if __name__ == "__main__":
    unittest.main()
