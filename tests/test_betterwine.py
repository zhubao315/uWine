import glob
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys_path = str(ROOT)


def load_seed(name):
    return json.loads((ROOT / "data" / "seed" / name).read_text(encoding="utf-8"))


def all_entity_ids():
    ids = set()
    for p in glob.glob(str(ROOT / "data" / "seed" / "*.json")):
        try:
            for e in json.loads(Path(p).read_text(encoding="utf-8")).get("entities", []):
                ids.add(e["id"])
        except Exception:
            continue
    return ids


class TestBetterWineWineries(unittest.TestCase):
    def test_wave_entities(self):
        ents = load_seed("wineries-betterwine.json")["entities"]
        self.assertGreaterEqual(len(ents), 21)
        ids = {e["id"] for e in ents}
        for expected in ("winery-thorle", "winery-el-coto", "winery-donnafugata",
                         "winery-val-des-pins", "winery-boudau", "winery-vineland",
                         "winery-cono-sur", "winery-eguren-ugarte", "winery-catena-zapata",
                         "winery-trapiche"):
            self.assertIn(expected, ids)
        region_ids = all_entity_ids()
        for e in ents:
            self.assertEqual(e["verification_status"], "pending", e["id"])
            self.assertTrue((e.get("attributes") or {}).get("centroid"), e["id"])
            self.assertTrue((e.get("attributes") or {}).get("grapes"), e["id"])
            for pid in e.get("parent_ids") or []:
                self.assertIn(pid, region_ids, f"{e['id']} parent {pid}")
            for g in (e.get("attributes") or {}).get("gallery") or []:
                asset = ROOT / "apps" / "site" / "public" / g["src"].lstrip("/")
                self.assertTrue(asset.exists(), f"gallery missing {g['src']}")

    def test_thorle_and_elcoto_wine_counts(self):
        ents = {e["id"]: e for e in load_seed("wineries-betterwine.json")["entities"]}
        self.assertGreaterEqual(len(ents["winery-thorle"]["attributes"]["wines"]), 12)
        self.assertGreaterEqual(len(ents["winery-el-coto"]["attributes"]["wines"]), 4)
        self.assertGreaterEqual(len(ents["winery-val-des-pins"]["attributes"]["wines"]), 6)

    def test_no_prices_or_contacts(self):
        text = (ROOT / "data" / "seed" / "wineries-betterwine.json").read_text(encoding="utf-8")
        self.assertEqual(re.findall(r"1[3-9]\d{9}", text), [])
        self.assertEqual(re.findall(r"[\w.+-]+@[\w-]+\.[\w.]+", text), [])
        for bad in ("经销价", "批发价", "会员价", "指导零售价", "¥", "￥"):
            self.assertNotIn(bad, text)


class TestBetterWineRegionsAndGrapes(unittest.TestCase):
    def test_w7_entities(self):
        ents = {e["id"]: e for e in load_seed("appellations-w7.json")["entities"]}
        for expected in ("region-san-juan", "appellation-pedernal-valley",
                         "appellation-pantelleria", "appellation-saulheim",
                         "appellation-cotes-du-roussillon-villages",
                         "appellation-gres-de-montpellier", "appellation-saint-drezery",
                         "region-california", "region-san-juan"):
            self.assertIn(expected, ents)
        self.assertIn("region-san-juan", ents["appellation-pedernal-valley"]["parent_ids"])
        self.assertIn("region-sicily", ents["appellation-pantelleria"]["parent_ids"])

    def test_new_grapes(self):
        grapes = load_seed("grapes-betterwine.json")["varieties"]
        ids = {g["id"] for g in grapes}
        self.assertEqual(ids, {"verdejo", "scheurebe", "carricante",
                               "muscat-of-alexandria", "graciano", "torrontes-riojano"})
        region_ids = all_entity_ids()
        for g in grapes:
            for field in ("zh", "en", "flavor", "typical_regions", "winemaking"):
                self.assertTrue(g.get(field), f"{g['id']} missing {field}")
            for rid in g["typical_regions"]:
                self.assertIn(rid, region_ids, f"{g['id']} -> {rid}")

    def test_region_masterclass_patches(self):
        found = {}
        for p in glob.glob(str(ROOT / "data" / "seed" / "*.json")):
            if Path(p).name in ("images.json", "grape-images.json"):
                continue
            for e in json.loads(Path(p).read_text(encoding="utf-8")).get("entities", []):
                mc = (e.get("attributes") or {}).get("masterclass")
                if mc:
                    found[e["id"]] = mc
        for expected in ("region-rioja", "region-ribera-del-duero", "region-rueda",
                         "region-mendoza", "region-ningxia-helan", "region-rheinhessen",
                         "region-niagara", "region-california"):
            self.assertIn(expected, found)
        self.assertGreaterEqual(len(found["region-mendoza"]["soils"]), 10)


class TestBetterWineDisposition(unittest.TestCase):
    def test_all_56_files_dispositioned(self):
        data = json.loads((ROOT / "docs" / "qa" / "betterwine-disposition.json").read_text(encoding="utf-8"))
        self.assertEqual(data["total_files"], 56)
        self.assertEqual(len(data["files"]), 56)
        by = data["by_disposition"]
        self.assertGreaterEqual(by.get("excluded-price", 0), 7)
        self.assertGreaterEqual(by.get("excluded-spirits", 0), 3)
        self.assertGreaterEqual(by.get("built", 0), 20)


if __name__ == "__main__":
    unittest.main()
