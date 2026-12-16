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
