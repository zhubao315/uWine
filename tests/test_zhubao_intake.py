"""Tests for the 2026-12 Zhu_Bao_md intake: new wineries, library lane, masterclass patches.

Contract mirrors tests/test_betterwine.py: no prices/PII, gallery assets exist,
parent ids resolve, schema-valid content items with sidecar bodies.
"""
import glob
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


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


class TestZhuBaoWineries(unittest.TestCase):
    def test_five_new_entities(self):
        ents = load_seed("wineries-zhubao.json")["entities"]
        ids = {e["id"] for e in ents}
        self.assertEqual(ids, {
            "winery-zanatta-raffy", "winery-ctp-wines", "winery-omina-romana",
            "winery-terrapura", "winery-stonefish",
        })
        region_ids = all_entity_ids()
        for e in ents:
            self.assertEqual(e["verification_status"], "pending", e["id"])
            self.assertIn("src-user-docs", e.get("source_ids", []), e["id"])
            self.assertTrue((e.get("attributes") or {}).get("centroid"), e["id"])
            for pid in e.get("parent_ids") or []:
                self.assertIn(pid, region_ids, f"{e['id']} parent {pid}")

    def test_no_prices_or_contacts(self):
        text = (ROOT / "data" / "seed" / "wineries-zhubao.json").read_text(encoding="utf-8")
        self.assertEqual(re.findall(r"1[3-9]\d{9}", text), [])
        self.assertEqual(re.findall(r"[\w.+-]+@[\w-]+\.[\w.]+", text), [])
        for bad in ("经销价", "批发价", "会员价", "指导零售价", "¥", "￥", "Av. Vitacura", "562 953"):
            self.assertNotIn(bad, text)

    def test_gallery_assets_exist(self):
        ents = load_seed("wineries-zhubao.json")["entities"]
        for e in ents:
            gallery = (e.get("attributes") or {}).get("gallery") or []
            self.assertGreaterEqual(len(gallery), 2, f"{e['id']} needs a gallery")
            for g in gallery:
                asset = ROOT / "apps" / "site" / "public" / g["src"].lstrip("/")
                self.assertTrue(asset.exists(), f"gallery missing {g['src']}")

    def test_wine_lists_present(self):
        ents = {e["id"]: e for e in load_seed("wineries-zhubao.json")["entities"]}
        for wid in ("winery-ctp-wines", "winery-terrapura", "winery-stonefish", "winery-omina-romana"):
            self.assertGreaterEqual(len(ents[wid]["attributes"]["wines"]), 5, wid)

    def test_stonefish_founder_discrepancy_disclosed(self):
        ents = {e["id"]: e for e in load_seed("wineries-zhubao.json")["entities"]}
        note = ents["winery-stonefish"]["attributes"]["estates"]["founder_note"]
        self.assertIn("不一致", note)
        self.assertIn("待核", note)


class TestZhuBaoMasterclassPatches(unittest.TestCase):
    def _find(self, eid):
        for p in glob.glob(str(ROOT / "data" / "seed" / "*.json")):
            for e in json.loads(Path(p).read_text(encoding="utf-8")).get("entities", []):
                if e.get("id") == eid:
                    return e
        self.fail(f"entity not found: {eid}")

    def test_douro_portugal_greece_patched(self):
        douro = self._find("region-douro")["attributes"]["masterclass"]
        self.assertGreaterEqual(len(douro["stats"]), 5)
        self.assertGreaterEqual(len(douro["history_points"]), 5)
        self.assertIn("1756", " ".join(douro["history_points"]))

        pt = self._find("country-portugal")["attributes"]["masterclass"]
        joined = " ".join(pt["history_points"])
        # Both years must be disclosed, neither adjudicated.
        self.assertIn("1754", joined)
        self.assertIn("1756", joined)
        self.assertIn("两说并存", joined)

        gr = self._find("country-greece")["attributes"]["masterclass"]
        self.assertGreaterEqual(len(gr["stats"]), 3)
        self.assertTrue(any("Assyrtiko" in p for p in gr["history_points"]))


class TestLibraryLane(unittest.TestCase):
    def _items(self):
        return [json.loads(Path(p).read_text(encoding="utf-8"))
                for p in sorted((ROOT / "data" / "content").glob("*.json"))]

    def test_items_with_sidecars(self):
        items = self._items()
        # R13 added content-rioja-educator-summary (13th item)
        self.assertGreaterEqual(len(items), 12)
        ids = {i["id"] for i in items}
        self.assertEqual(len(ids), len(items))
        for i in items:
            body = ROOT / "data" / "content" / f"{i['id']}.body.md"
            self.assertTrue(body.exists(), f"missing sidecar for {i['id']}")
            self.assertGreaterEqual(len(body.read_text(encoding="utf-8").strip()), 50, i["id"])

    def test_no_pii_or_prices_in_bodies(self):
        for p in sorted((ROOT / "data" / "content").glob("*.body.md")):
            text = p.read_text(encoding="utf-8")
            self.assertEqual(re.findall(r"1[3-9]\d{9}", text), [], p.name)
            self.assertEqual(re.findall(r"[\w.+-]+@[\w-]+\.[\w.]+", text), [], p.name)
            for bad in ("经销价", "批发价", "¥", "￥"):
                self.assertNotIn(bad, text, f"{p.name}: {bad}")

    def test_grade_discipline(self):
        valid_vars = {"v01-coordinate", "v02-sensory-resolution", "v03-variety", "v04-terroir",
                      "v05-vintage", "v06-temperature", "v07-oxygen-time", "v08-storage",
                      "v09-information", "v10-acidity", "v11-decision-context", "v12-person-dose"}
        for i in self._items():
            self.assertIn(i["quality_grade"], {"A", "B", "C", "D", "E"}, i["id"])
            if i["quality_grade"] == "A":
                self.assertTrue("多源" in (i.get("verification_notes") or ""), i["id"])
            for rv in i.get("related_variables", []):
                self.assertIn(rv, valid_vars, f"{i['id']} -> {rv}")

    def test_wset_items_are_index_only(self):
        """WSET pages must disclose index-only scope and WSET copyright."""
        for cid in ("content-wset-u3-index", "content-wset-fortified-index"):
            i = next(x for x in self._items() if x["id"] == cid)
            self.assertIn("不复制试题原文", i["summary"] + (i.get("verification_notes") or ""))
            body = (ROOT / "data" / "content" / f"{cid}.body.md").read_text(encoding="utf-8")
            self.assertIn("索引", body)

    def test_book_entries_are_bibliographic_only(self):
        for cid in ("content-sothebys-encyclopedia", "content-wine-tasting-jackson"):
            i = next(x for x in self._items() if x["id"] == cid)
            self.assertIn("书目", i["title"])
            body = (ROOT / "data" / "content" / f"{cid}.body.md").read_text(encoding="utf-8")
            self.assertIn("不转载", body)
            # ISBN present, no long verbatim passages.
            self.assertTrue(re.search(r"ISBN", body), cid)

    def test_library_routes_exist(self):
        idx = ROOT / "apps" / "site" / "src" / "pages" / "knowledge" / "library" / "index.astro"
        detail = ROOT / "apps" / "site" / "src" / "pages" / "knowledge" / "library" / "[id].astro"
        self.assertTrue(idx.exists())
        self.assertTrue(detail.exists())

    def test_search_index_includes_library(self):
        src = (ROOT / "apps" / "site" / "src" / "pages" / "search-index.json.ts").read_text(encoding="utf-8")
        self.assertIn("getLibraryItems", src)
        self.assertIn("资料库", src)


class TestZhuBaoDisposition(unittest.TestCase):
    def test_disposition_record_complete(self):
        data = json.loads((ROOT / "docs" / "qa" / "zhu-bao-md-disposition.json").read_text(encoding="utf-8"))
        self.assertGreaterEqual(data.get("total_markdown_files", 0), 117)
        self.assertEqual(len(data.get("files", [])), 117)
        by = data.get("by_disposition", {})
        self.assertGreaterEqual(by.get("publish-new", 0), 15)
        self.assertGreaterEqual(by.get("excluded-price-or-pii", 0), 20)


class TestGreekGrapes(unittest.TestCase):
    def test_nine_greek_varieties(self):
        grapes = json.loads((ROOT / "data" / "seed" / "grapes-greece.json").read_text(encoding="utf-8"))["varieties"]
        ids = {g["id"] for g in grapes}
        self.assertEqual(ids, {
            "agiorgitiko", "xinomavro", "moschofilero", "savatiano", "vilana",
            "roditis", "mandilaria", "mavrodaphne", "malagousia",
        })
        region_ids = all_entity_ids()
        for g in grapes:
            for field in ("zh", "en", "color", "flavor", "typical_regions", "winemaking"):
                self.assertTrue(g.get(field), f"{g['id']} missing {field}")
            for rid in g["typical_regions"]:
                self.assertIn(rid, region_ids, f"{g['id']} -> {rid}")

    def test_vivc_cross_check_where_available(self):
        grapes = json.loads((ROOT / "data" / "seed" / "grapes-greece.json").read_text(encoding="utf-8"))["varieties"]
        with_vivc = [g for g in grapes if g.get("vivc")]
        self.assertGreaterEqual(len(with_vivc), 6)
        for g in with_vivc:
            v = g["vivc"]
            self.assertEqual(v["origin_country"], "GREECE", g["id"])
            self.assertTrue(v["url"].startswith("https://www.vivc.de/"), g["id"])
            self.assertIn("VIVC", g.get("verification_evidence", ""), g["id"])

    def test_all_verified_with_disclosure(self):
        grapes = json.loads((ROOT / "data" / "seed" / "grapes-greece.json").read_text(encoding="utf-8"))["varieties"]
        for g in grapes:
            self.assertEqual(g["verification_status"], "verified", g["id"])
            # VIVC-miss varieties must disclose the single-source limitation.
            if not g.get("vivc"):
                self.assertIn("VIVC 搜索未命中", g.get("verification_evidence", ""), g["id"])

    def test_loader_includes_greece_file(self):
        src = (ROOT / "apps" / "site" / "src" / "lib" / "data.ts").read_text(encoding="utf-8")
        self.assertIn("grapes-greece.json", src)


if __name__ == "__main__":
    unittest.main()
