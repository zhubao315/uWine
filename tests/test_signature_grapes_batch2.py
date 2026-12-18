"""Signature grape batch 2 (2026-12-18): remaining >=2x gap varieties.

Guards the 8 new varieties in grapes-world.json (Pinot Blanc, Kadarka,
Plavac Mali, Vidal Blanc, Koshu, Ribolla Gialla, Terrano, País), their
synonym resolution for the exact seed reference strings, disclosure
constraints for VIVC spelling misses / biotype records, and export
integration. All checks offline.
"""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from pipelines.sommelier.recommendation import (  # noqa: E402
    _flavor,
    _match_grape_by_name,
    _normalize_level,
    load_grape_data_id_map,
)

BATCH_IDS = [
    "pinot-blanc", "kadarka", "plavac-mali", "vidal",
    "koshu", "ribolla-gialla", "terrano", "pais",
]


def load_seed(name):
    return json.loads((ROOT / "data" / "seed" / name).read_text(encoding="utf-8"))


class TestWorldBatch(unittest.TestCase):
    def setUp(self):
        self.data = load_seed("grapes-world.json")
        self.by_id = {v["id"]: v for v in self.data["varieties"]}

    def test_eight_varieties_present(self):
        self.assertEqual(len(self.data["varieties"]), 8)
        for gid in BATCH_IDS:
            self.assertIn(gid, self.by_id, gid)

    def test_all_verified_with_evidence(self):
        for gid in BATCH_IDS:
            v = self.by_id[gid]
            self.assertEqual(v["verification_status"], "verified", gid)
            self.assertTrue(v.get("verification_evidence"), gid)
            self.assertIn("2026-12-18", v["verification_evidence"], gid)

    def test_vivc_blocks_wellformed(self):
        for gid in BATCH_IDS:
            vivc = self.by_id[gid].get("vivc")
            self.assertIsNotNone(vivc, f"{gid} missing vivc block")
            self.assertIsInstance(vivc["number"], int)
            self.assertTrue(vivc["prime_name"])
            self.assertIn("vivc.de", vivc["url"])
            self.assertEqual(vivc["accessed"], "2026-12-18")
            if vivc["pedigree_markers"] == "未记录":
                self.assertFalse(vivc["full_pedigree"], gid)

    def test_wiring_targets_exist(self):
        entity_ids = set()
        for f in sorted((ROOT / "data" / "seed").glob("*.json")):
            if f.name in ("wineries.json", "images.json"):
                continue
            try:
                d = json.loads(f.read_text(encoding="utf-8"))
            except Exception:
                continue
            for e in d.get("entities", []):
                entity_ids.add(e["id"])
        for gid in BATCH_IDS:
            regions = self.by_id[gid].get("typical_regions") or []
            self.assertTrue(regions, f"{gid} has no typical_regions")
            for rid in regions:
                self.assertIn(rid, entity_ids, f"{gid} -> {rid}")

    def test_structure_levels_grounded(self):
        # Only where the article states levels explicitly.
        expect = {
            "kadarka": ("full", None, None),          # full, easily recognizable taste
            "plavac-mali": (None, "high", None),      # high in ... grape tannins
            "vidal": (None, None, "high"),            # due to its high acidity and sugar potential
            "pinot-blanc": (None, None, "high"),      # rather high in acidity
            "ribolla-gialla": ("light", None, "high"),  # light bodied wine with high acidity
        }
        for gid, (body, tannin, acidity) in expect.items():
            flavor = _flavor(self.by_id[gid])
            if body is not None:
                self.assertEqual(_normalize_level(flavor.get("body"), kind="body"), body, gid)
            if tannin is not None:
                self.assertEqual(_normalize_level(flavor.get("tannin"), kind="tannin"), tannin, gid)
            if acidity is not None:
                self.assertEqual(_normalize_level(flavor.get("acidity"), kind="acidity"), acidity, gid)

    def test_koshu_color_aligned_to_vivc(self):
        # VIVC berry skin ROSE -> pink, per Moschofilero/Roditis precedent;
        # the white-wine vinification is disclosed in notes.
        self.assertEqual(self.by_id["koshu"]["color"], "pink")
        self.assertIn("ROSE", self.by_id["koshu"].get("notes", ""))

    def test_disclosure_constraints(self):
        # VIVC spelling misses must be disclosed, never hidden.
        self.assertIn("REBULA", self.by_id["ribolla-gialla"]["vivc"]["note"])
        self.assertIn("TERAN", self.by_id["terrano"]["vivc"]["note"])
        self.assertIn("PAIS", self.by_id["pais"]["vivc"]["note"])
        # Terrano's name-collision caveat must survive in the entry.
        self.assertIn("Teran", self.by_id["terrano"]["origin"])


class TestSynonymResolution(unittest.TestCase):
    """The exact seed reference strings must resolve via the real matcher."""

    def setUp(self):
        self.index = load_grape_data_id_map()

    def test_seed_references_resolve(self):
        cases = {
            "weissburgunder (pinot blanc)": "pinot-blanc",
            "pais (country)": "pais",
            "kadarka": "kadarka",
            "plavac mali": "plavac-mali",
            "vidal": "vidal",
            "koshu": "koshu",
            "rebula (ribolla gialla)": "ribolla-gialla",
            "teran": "terrano",
        }
        for ref, _gid in cases.items():
            self.assertIsNotNone(_match_grape_by_name(ref, self.index), ref)

    def test_canonical_names_resolve(self):
        data = load_seed("grapes-world.json")
        for v in data["varieties"]:
            self.assertIsNotNone(
                _match_grape_by_name(v["en"], self.index), f"canonical {v['en']}"
            )


class TestSommelierExportIntegration(unittest.TestCase):
    def setUp(self):
        self.data = load_seed("sommelier-candidates.json")
        self.grape_ids = {g["id"] for g in self.data["grapes"]}

    def test_all_eight_exported(self):
        for gid in BATCH_IDS:
            self.assertIn(gid, self.grape_ids, gid)

    def test_grape_count(self):
        # 60 after batch 1; +8 this batch.
        self.assertGreaterEqual(len(self.data["grapes"]), 68)


class TestLoaderRegistration(unittest.TestCase):
    def test_data_ts_registers_world_file(self):
        src = (ROOT / "apps" / "site" / "src" / "lib" / "data.ts").read_text(encoding="utf-8")
        self.assertIn("grapes-world.json", src)


if __name__ == "__main__":
    unittest.main()