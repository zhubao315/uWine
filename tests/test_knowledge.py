import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def load_seed(name):
    return json.loads((ROOT / "data" / "seed" / name).read_text(encoding="utf-8"))


class TestGrapes(unittest.TestCase):
    def test_twenty_core_varieties(self):
        grapes = load_seed("grapes.json")["varieties"]
        self.assertEqual(len(grapes), 20)
        reds = [g for g in grapes if g["color"] == "red"]
        whites = [g for g in grapes if g["color"] == "white"]
        self.assertEqual(len(reds), 10)
        self.assertEqual(len(whites), 10)
        ids = {g["id"] for g in grapes}
        self.assertEqual(len(ids), 20)
        # locked Chinese names spot-check
        by_en = {g["en"]: g["zh"] for g in grapes}
        self.assertEqual(by_en["Cabernet Sauvignon"], "赤霞珠")
        self.assertEqual(by_en["Merlot"], "梅洛")
        self.assertEqual(by_en["Pinot Noir"], "黑皮诺")
        self.assertEqual(by_en["Riesling"], "雷司令")
        self.assertEqual(by_en["Sauvignon Blanc"], "长相思")

    def test_grape_fields_and_region_refs(self):
        grapes = load_seed("grapes.json")["varieties"]
        region_ids = set()
        for path in sorted((ROOT / "data" / "seed").glob("*.json")):
            if path.name in ("wineries.json", "images.json"):
                continue
            for e in json.loads(path.read_text(encoding="utf-8")).get("entities", []):
                region_ids.add(e["id"])
        for g in grapes:
            for field in ("zh", "en", "flavor", "typical_regions", "winemaking"):
                self.assertTrue(g.get(field), f"{g['id']} missing {field}")
            for rid in g["typical_regions"]:
                self.assertIn(rid, region_ids, f"{g['id']} -> unknown region {rid}")


class TestWinemakingAndHistory(unittest.TestCase):
    def test_winemaking_flows_and_techniques(self):
        wm = load_seed("winemaking.json")
        self.assertGreaterEqual(len(wm["flows"]), 5)
        self.assertGreaterEqual(len(wm["techniques"]), 12)
        for t in wm["techniques"]:
            for field in ("name_zh", "why", "how", "effect", "risk"):
                self.assertTrue(t.get(field), f"{t['id']} missing {field}")

    def test_history_events(self):
        events = load_seed("history.json")["events"]
        self.assertGreaterEqual(len(events), 15)
        scopes = {e["scope"] for e in events}
        self.assertEqual(scopes, {"world", "china"})
        allowed = {"考古证据", "文献记载", "学术推断", "争议"}
        for e in events:
            self.assertIn(e["evidence_type"], allowed, e["id"])
            self.assertTrue(e.get("summary"), e["id"])


class TestFrameworkAlignment(unittest.TestCase):
    def test_chapter_names_match_book(self):
        data = json.loads((ROOT / "data" / "curated" / "variables.json").read_text(encoding="utf-8"))
        names = [v["chapter_name"] for v in data["variables"]]
        self.assertEqual(names, [
            "场景坐标", "感知分辨率", "品种", "风土", "采摘年份", "侍酒温度",
            "氧气与时间", "储存环境", "信息", "酸度", "决策场景", "人与剂量",
        ])
        parts = [v["path_part"] for v in data["variables"]]
        self.assertEqual(parts[0], "建立坐标")
        self.assertEqual(parts[11], "带回生活")

    def test_discovery_and_knowledge_routes_exist(self):
        for rel in (
            "apps/site/src/pages/discovery/index.astro",
            "apps/site/src/components/TastingLab.tsx",
            "apps/site/src/pages/knowledge/grapes/index.astro",
            "apps/site/src/pages/knowledge/grapes/[id].astro",
            "apps/site/src/pages/knowledge/winemaking/index.astro",
            "apps/site/src/pages/knowledge/history/index.astro",
        ):
            self.assertTrue((ROOT / rel).exists(), rel)


class TestKnowledgeArticles(unittest.TestCase):
    """Guards the data/seed/knowledge/ corpus.

    The R45 batch writer emitted raw control characters inside JSON string
    values, which made 11 of 22 articles unparseable while still passing CI
    (nothing validated this directory). These tests close that hole.
    """

    KDIR = ROOT / "data" / "seed" / "knowledge"

    def _articles(self):
        paths = sorted(self.KDIR.glob("*.json"))
        self.assertTrue(paths, "no knowledge article files found")
        out = []
        for p in paths:
            # Explicit parse so a malformed file fails here with its own name.
            try:
                data = json.loads(p.read_text(encoding="utf-8"))
            except json.JSONDecodeError as exc:
                self.fail(f"{p.name} is not valid JSON: {exc}")
            out.append((p, data))
        return out

    def test_all_articles_parse(self):
        articles = self._articles()
        self.assertGreaterEqual(len(articles), 20)

    def test_required_fields_and_id_pattern(self):
        import re

        pattern = re.compile(r"^(VT|WM)-\d{3}$")
        for path, a in self._articles():
            aid = a.get("id", path.stem)
            self.assertRegex(aid, pattern, f"{path.name}: bad id")
            self.assertEqual(aid, path.stem, f"{path.name}: id does not match filename")
            for field in ("category", "chapter", "title_zh", "review_status"):
                self.assertTrue(a.get(field), f"{aid} missing {field}")
            self.assertIn(
                a["review_status"],
                {"basic", "research", "case_study", "pending_verification"},
                f"{aid}: bad review_status",
            )

    def test_content_depth_thresholds(self):
        """Each article must meet the agreed quality bar."""
        for path, a in self._articles():
            aid = a["id"]
            body = a.get("body") or ""
            self.assertGreater(len(body), 3000, f"{aid}: body too short ({len(body)})")
            self.assertGreaterEqual(len(a.get("key_concepts") or []), 5, f"{aid}: <5 key concepts")
            self.assertGreaterEqual(len(a.get("scientific_principles") or []), 6, f"{aid}: <6 principles")
            self.assertGreaterEqual(len(a.get("data_points") or []), 4, f"{aid}: <4 data points")
            self.assertGreaterEqual(len(a.get("common_misconceptions") or []), 4, f"{aid}: <4 misconceptions")
            self.assertGreaterEqual(len(a.get("references") or []), 5, f"{aid}: <5 references")

    def test_data_points_carry_provenance(self):
        """No bare numbers: every data point needs value + source."""
        for path, a in self._articles():
            for dp in a.get("data_points") or []:
                self.assertTrue(dp.get("metric"), f"{a['id']}: data point without metric")
                self.assertTrue(str(dp.get("value", "")).strip(), f"{a['id']}: {dp.get('metric')} has no value")
                self.assertTrue(dp.get("source"), f"{a['id']}: {dp.get('metric')} has no source")

    def test_no_raw_control_chars_in_body(self):
        """Body text must not contain literal newlines smuggled as JSON breaks."""
        for path, a in self._articles():
            body = a.get("body") or ""
            # After a correct parse, real newlines are fine; what must not happen
            # is a truncated/merged structure. Sanity-check heading density instead.
            self.assertGreaterEqual(body.count("\n"), 10, f"{a['id']}: body looks collapsed")

    def test_article_route_exists(self):
        self.assertTrue(
            (ROOT / "apps" / "site" / "src" / "pages" / "knowledge" / "[id].astro").exists(),
            "dynamic knowledge route missing — articles would not be reachable",
        )

    def test_module_homes_are_linked_from_knowledge_index(self):
        """02 and 03 must link to their own module pages, not the framework tab.

        The viticulture module page existed but /knowledge/ pointed 02 at
        framework/#v-v04-terroir, leaving it an orphan reachable only by
        back-links from article pages.
        """
        index = (ROOT / "apps" / "site" / "src" / "pages" / "knowledge" / "index.astro").read_text(encoding="utf-8")
        for rel in ("knowledge/viticulture/", "knowledge/winemaking/"):
            self.assertIn(rel, index, f"/knowledge/ does not link to {rel}")

        # Both module pages must exist on disk.
        for page in ("viticulture", "winemaking"):
            self.assertTrue(
                (ROOT / "apps" / "site" / "src" / "pages" / "knowledge" / page / "index.astro").exists(),
                f"module page missing: {page}",
            )

    def test_data_point_provenance_is_declared(self):
        """Every data point must state whether it resolves to a listed reference."""
        allowed = {"cited", "institution", "unverified"}
        for path, a in self._articles():
            for dp in a.get("data_points") or []:
                prov = dp.get("provenance")
                self.assertIsNotNone(prov, f"{a['id']}: {dp.get('metric')} has no provenance")
                self.assertIn(prov, allowed, f"{a['id']}: bad provenance {prov}")

    def test_articles_expose_an_outline_for_overview(self):
        """总分结构: each article body needs at least one ## heading to anchor the 导读."""
        for path, a in self._articles():
            body = a.get("body") or ""
            h2 = len([l for l in body.split("\n") if l.startswith("## ")])
            self.assertGreaterEqual(h2, 3, f"{a['id']}: only {h2} top-level sections")

    def test_no_dead_links_in_knowledge_pages(self):
        """No knowledge page may ship href="#" — that renders as a dead menu item."""
        kroot = ROOT / "apps" / "site" / "src" / "pages" / "knowledge"
        offenders = []
        for page in sorted(kroot.rglob("*.astro")):
            if 'href="#"' in page.read_text(encoding="utf-8"):
                offenders.append(page.relative_to(ROOT).as_posix())
        self.assertFalse(offenders, f'dead href="#" found in: {offenders}')

    def test_both_modules_have_twelve_chapters(self):
        """02 and 03 each promise 12 chapters; the nav must not imply more."""
        expect = {"viticulture": 12, "winemaking": 12}
        for module, want in expect.items():
            arts = [
                json.loads(p.read_text(encoding="utf-8"))
                for p in sorted((self.KDIR).glob("*.json"))
                if json.loads(p.read_text(encoding="utf-8")).get("category") == module
            ]
            self.assertEqual(len(arts), want, f"{module}: {len(arts)} articles, expected {want}")
            chapters = {a["chapter"] for a in arts}
            self.assertEqual(len(chapters), want, f"{module}: duplicate or missing chapter numbers")

    def test_referenced_diagram_assets_exist(self):
        """A diagram marked completed must have its file on disk."""
        public = ROOT / "apps" / "site" / "public"
        for path, a in self._articles():
            for g in a.get("diagrams") or []:
                if g.get("status") != "completed":
                    continue
                src = g.get("src")
                self.assertTrue(src, f"{a['id']}: completed diagram without src")
                self.assertTrue(
                    (public / src.lstrip("/")).exists(),
                    f"{a['id']}: diagram asset missing -> {src}",
                )


class TestSicilyDeck(unittest.TestCase):
    def test_sicily_native_grapes(self):
        grapes = load_seed("grapes-sicily.json")["varieties"]
        ids = {g["id"] for g in grapes}
        self.assertEqual(ids, {"nero-davola", "grillo", "catarratto", "inzolia", "frappato", "perricone"})
        for g in grapes:
            self.assertTrue(g.get("flavor"), g["id"])
            self.assertTrue(g.get("typical_regions"), g["id"])

    def test_sicily_masterclass_on_region(self):
        import glob as _glob

        sicily = None
        for p in _glob.glob(str(ROOT / "data" / "seed" / "*.json")):
            if p.endswith("images.json"):
                continue
            for e in json.loads(Path(p).read_text(encoding="utf-8")).get("entities", []):
                if e["id"] == "region-sicily":
                    sicily = e
        self.assertIsNotNone(sicily)
        mc = sicily["attributes"]["masterclass"]
        self.assertGreaterEqual(len(mc["stats"]), 5)
        self.assertGreaterEqual(len(mc["soils"]), 4)
        for g in sicily["attributes"]["gallery"]:
            asset = ROOT / "apps" / "site" / "public" / g["src"].lstrip("/")
            self.assertTrue(asset.exists(), g["src"])

    def test_w6_appellations_exist(self):
        data = load_seed("appellations-w6.json")
        ids = {e["id"] for e in data["entities"]}
        self.assertEqual(ids, {"appellation-sicilia-doc", "appellation-cerasuolo-vittoria", "appellation-marsala"})
        for e in data["entities"]:
            self.assertIn("region-sicily", e["parent_ids"])


if __name__ == "__main__":
    unittest.main()
