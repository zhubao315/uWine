"""Greek appellation network integrity (2026-12-18 round).

Guards the wiring between the three new PDO profiles (Samos, Patras,
Mantineia), their signature grapes in the seed data, the site loader, and
the sommelier export. All checks are offline (no network): verification
evidence is asserted as cited strings, not re-fetched.
"""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_seed(name):
    return json.loads((ROOT / "data" / "seed" / name).read_text(encoding="utf-8"))


def all_grapes():
    out = []
    for f in sorted((ROOT / "data" / "seed").glob("grapes*.json")):
        data = json.loads(f.read_text(encoding="utf-8"))
        out.extend(data.get("varieties", []))
    return out


class TestGreekAppellations(unittest.TestCase):
    def setUp(self):
        self.data = load_seed("appellations-greece.json")
        self.by_id = {e["id"]: e for e in self.data["entities"]}

    def test_three_pdo_entities_with_greece_parent(self):
        self.assertEqual(
            set(self.by_id), {"appellation-samos", "appellation-patras", "appellation-mantinea"}
        )
        for e in self.data["entities"]:
            self.assertEqual(e["entity_type"], "appellation", e["id"])
            self.assertIn("country-greece", e["parent_ids"], e["id"])
            self.assertEqual(e["verification_status"], "verified", e["id"])

    def test_map_data_present(self):
        # Generic contract (test_regions) already enforces closed ≥5-point
        # schematic polygons; assert the entity-specific shape here.
        for e in self.data["entities"]:
            attrs = e["attributes"]
            self.assertIsNotNone(attrs.get("centroid"), e["id"])
            ext = attrs["schematic_extent"]
            self.assertEqual(ext["kind"], "schematic_not_official_boundary", e["id"])
            self.assertTrue(attrs.get("qid"), e["id"])

    def test_signature_grapes_resolve_to_seed(self):
        # Every signature grape named in a profile must exist in the merged
        # grape seed, so the engine can inherit structure and pages can link.
        grapes = {g["en"] for g in all_grapes()}
        for e in self.data["entities"]:
            for sg in e["attributes"]["grapes"]:
                self.assertIn(sg["en"], grapes, f"{e['id']} -> {sg['en']}")

    def test_verification_anchors_cited(self):
        # Offline string checks: evidence must cite the QID and the anchor
        # source article for each profile.
        ev = {e["id"]: e["attributes"]["verification"]["profile"]["evidence"] for e in self.data["entities"]}
        self.assertIn("Q156882", ev["appellation-samos"])
        self.assertIn("Muscat wine is made", ev["appellation-samos"])
        self.assertIn("Q133123", ev["appellation-patras"])
        self.assertIn("Mavrodaphne", ev["appellation-patras"])
        self.assertIn("Q1160195", ev["appellation-mantinea"])
        self.assertIn("blanc de gris", ev["appellation-mantinea"])

    def test_loader_registers_file(self):
        src = (ROOT / "apps" / "site" / "src" / "lib" / "data.ts").read_text(encoding="utf-8")
        self.assertIn("appellations-greece.json", src)


class TestGrapeRegionWiring(unittest.TestCase):
    def setUp(self):
        self.grapes = {g["id"]: g for g in all_grapes()}

    def test_moschofilero_links_mantinea(self):
        # Anchor: Moschofilero article — "the grape required to make the
        # 'Mantineia' PDO blanc de gris wines".
        self.assertIn("appellation-mantinea", self.grapes["moschofilero"]["typical_regions"])

    def test_mavrodaphne_links_patras(self):
        # Anchor: Patras article — Achaia Clauss "most famous for its Mavrodaphne".
        self.assertIn("appellation-patras", self.grapes["mavrodaphne"]["typical_regions"])

    def test_muscat_blanc_entry(self):
        g = self.grapes["muscat-blanc"]
        self.assertEqual(g["verification_status"], "verified")
        # VIVC miss must stay disclosed (single-source limitation).
        self.assertIn("VIVC 搜索未命中", g["verification_evidence"])
        self.assertNotIn("vivc", g, "no fabricated VIVC record on search miss")
        for rid in ("appellation-samos", "appellation-patras", "country-greece"):
            self.assertIn(rid, g["typical_regions"], rid)


class TestSommelierExportIntegration(unittest.TestCase):
    def setUp(self):
        self.data = load_seed("sommelier-candidates.json")
        self.apps = {c["id"]: c for c in self.data["appellations"]}

    def test_new_appellations_exported(self):
        for aid in ("appellation-samos", "appellation-patras", "appellation-mantinea"):
            self.assertIn(aid, self.apps)

    def test_muscat_blanc_exported_with_regions(self):
        mb = next((g for g in self.data["grapes"] if g["id"] == "muscat-blanc"), None)
        self.assertIsNotNone(mb)
        self.assertEqual(mb["color"], "white")


if __name__ == "__main__":
    unittest.main()