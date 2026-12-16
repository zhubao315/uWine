import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from pipelines.verification.checker import find_forbidden  # noqa: E402


class TestWineries(unittest.TestCase):
    def load(self, name):
        return json.loads((ROOT / "data" / "seed" / name).read_text(encoding="utf-8"))["entities"]

    def test_feudo_arancio_from_ppt(self):
        wineries = self.load("wineries.json")
        feudo = next((e for e in wineries if e["id"] == "winery-feudo-arancio"), None)
        self.assertIsNotNone(feudo)
        self.assertIn("region-sicily", feudo["parent_ids"])
        attrs = feudo["attributes"]
        self.assertGreaterEqual(len(attrs.get("wines") or []), 2)
        self.assertTrue((attrs.get("estates") or {}).get("sambuca_ha"))
        for g in attrs.get("gallery") or []:
            asset = ROOT / "apps" / "site" / "public" / g["src"].lstrip("/")
            self.assertTrue(asset.exists(), f"gallery asset missing: {g['src']}")

    def test_winery_sample_layer(self):
        wineries = [e for e in self.load("wineries.json") if e["entity_type"] == "winery"]
        self.assertGreaterEqual(len(wineries), 7)
        region_ids = {e["id"] for e in self.load("regions.json")}
        for w in wineries:
            self.assertEqual(w["verification_status"], "pending", f"{w['id']} must stay pending until verified")
            centroid = (w.get("attributes") or {}).get("centroid")
            self.assertIsNotNone(centroid, f"{w['id']} missing centroid")
            lon, lat = centroid
            self.assertTrue(-180 <= lon <= 180 and -90 <= lat <= 90)
            for pid in w.get("parent_ids") or []:
                self.assertIn(pid, region_ids, f"{w['id']} parent {pid} missing")
            self.assertIn("src-wikidata", w.get("source_ids") or [])
            self.assertTrue((w.get("attributes") or {}).get("grapes"), f"{w['id']} missing grapes")

    def test_no_forbidden_claims_in_wineries(self):
        text = (ROOT / "data" / "seed" / "wineries.json").read_text(encoding="utf-8")
        self.assertEqual(find_forbidden(text), [])


if __name__ == "__main__":
    unittest.main()
