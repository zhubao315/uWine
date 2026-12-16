import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from pipelines.verification.checker import find_forbidden  # noqa: E402


def load_regions():
    ents = []
    for path in sorted((ROOT / "data" / "seed").glob("*.json")):
        if path.name in ("wineries.json", "images.json"):
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        if "entities" in data:
            ents.extend(data["entities"])
    return ents


class TestRegionsData(unittest.TestCase):
    def test_comprehensive_coverage(self):
        ents = load_regions()
        regions = [e for e in ents if e["entity_type"] in ("region", "appellation")]
        countries = [e for e in ents if e["entity_type"] == "country"]
        self.assertGreaterEqual(len(regions), 100, f"expected >=100 regions/appellations, got {len(regions)}")
        self.assertGreaterEqual(len(countries), 25)

    def test_every_region_has_map_data(self):
        for e in load_regions():
            if e["entity_type"] == "country":
                continue
            attrs = e.get("attributes") or {}
            centroid = attrs.get("centroid")
            self.assertIsNotNone(centroid, f"{e['id']} missing centroid")
            lon, lat = centroid
            self.assertTrue(-180 <= lon <= 180 and -90 <= lat <= 90, f"{e['id']} centroid out of range")
            ext = attrs.get("schematic_extent") or {}
            self.assertEqual(ext.get("kind"), "schematic_not_official_boundary", f"{e['id']} extent not labelled schematic")
            ring = ext.get("polygon") or []
            self.assertGreaterEqual(len(ring), 5, f"{e['id']} polygon too small")
            self.assertEqual(ring[0], ring[-1], f"{e['id']} polygon not closed")
            for lon2, lat2 in ring:
                self.assertTrue(-180 <= lon2 <= 180 and -90 <= lat2 <= 90, f"{e['id']} polygon point out of range")

    def test_regions_have_terroir_grapes_and_sources(self):
        for e in load_regions():
            if e["entity_type"] != "region":
                continue
            attrs = e.get("attributes") or {}
            terroir = attrs.get("terroir") or {}
            for key in ("climate", "soil", "terrain", "human"):
                self.assertTrue(terroir.get(key), f"{e['id']} missing terroir.{key}")
            self.assertTrue(attrs.get("grapes"), f"{e['id']} missing grapes")
            self.assertIn("src-wikidata", e.get("source_ids") or [], f"{e['id']} missing wikidata source")

    def test_parent_references_resolve(self):
        ents = load_regions()
        ids = {e["id"] for e in ents}
        for e in ents:
            for pid in e.get("parent_ids") or []:
                self.assertIn(pid, ids, f"{e['id']} parent {pid} not found")

    def test_no_forbidden_claims(self):
        for path in sorted((ROOT / "data" / "seed").glob("*.json")):
            if path.name == "images.json":
                continue
            text = path.read_text(encoding="utf-8")
            self.assertEqual(find_forbidden(text), [], path.name)

    def test_collected_coordinates_present(self):
        raw = json.loads((ROOT / "data" / "raw" / "wikidata-regions.json").read_text(encoding="utf-8"))
        self.assertGreaterEqual(raw.get("with_coordinates", 0), 10)
        ents = {e["id"]: e for e in load_regions()}
        # spot-check: Burgundy coordinate came from the wine article on Wikidata
        self.assertEqual(ents["region-burgundy"]["attributes"]["centroid"], [4.8644, 47.0581])


class TestVerificationAndDetailPages(unittest.TestCase):
    def test_field_level_verification_present(self):
        ents = load_regions()
        regions = [e for e in ents if e["entity_type"] in ("region", "appellation")]
        verified = 0
        profile_verified = 0
        for e in regions:
            ver = (e.get("attributes") or {}).get("verification") or {}
            self.assertIn("coordinates", ver, f"{e['id']} missing coordinate verification")
            self.assertIn("profile", ver, f"{e['id']} missing profile verification")
            # profile may be verified (secondary cross-check) or pending, but a
            # verified profile MUST carry evidence and stay in sync with the entity.
            self.assertIn(ver["profile"]["status"], ("verified", "pending"), f"{e['id']} bad profile status")
            if ver["profile"]["status"] == "verified":
                profile_verified += 1
                self.assertTrue(ver["profile"].get("evidence"), f"{e['id']} profile verified without evidence")
                self.assertEqual(e["verification_status"], "verified")
            if ver["coordinates"]["status"] == "verified":
                verified += 1
                self.assertTrue(ver["coordinates"].get("evidence"), f"{e['id']} verified without evidence")
        self.assertGreaterEqual(verified, 50, f"expected >=50 coordinate-verified regions, got {verified}")
        self.assertGreaterEqual(profile_verified, 40, f"expected >=40 profile-verified regions, got {profile_verified}")

    def test_images_are_licensed(self):
        path = ROOT / "data" / "seed" / "images.json"
        if not path.exists():
            self.skipTest("images.json not collected yet")
        images = json.loads(path.read_text(encoding="utf-8"))
        self.assertGreaterEqual(len(images), 100)
        for eid, img in images.items():
            lic = img.get("license") or ""
            self.assertTrue(
                lic.startswith(("CC BY", "CC0", "Public domain")),
                f"{eid} non-free license: {lic}",
            )
            self.assertTrue((img.get("thumb_url") or "").startswith("https://"), eid)

    def test_detail_route_exists(self):
        route = ROOT / "apps" / "site" / "src" / "pages" / "atlas" / "[id].astro"
        self.assertTrue(route.exists())
        text = route.read_text(encoding="utf-8")
        self.assertIn("getStaticPaths", text)
        self.assertIn("AtlasMap", text)


if __name__ == "__main__":
    unittest.main()
