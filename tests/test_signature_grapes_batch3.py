"""Signature grape batch 3 (2026-12-18): single-reference gap varieties.

Guards the 14 new varieties in grapes-batch3.json, the naming-triangle
synonym resolutions (Zinfandel=Primitivo, Mourvèdre=Monastrell,
Macabeo=Viura, Vermentino=Rolle), disclosure constraints for VIVC misses
and leitname substitutions, and export integration. All checks offline.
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
    "aglianico", "dolcetto", "negroamaro", "verdicchio", "cortese",
    "fiano", "rondinella", "nerello-cappuccio", "vermentino", "mourvedre",
    "macabeo", "xarello", "silvaner", "zinfandel",
]


def load_seed(name):
    return json.loads((ROOT / "data" / "seed" / name).read_text(encoding="utf-8"))


class TestBatch3Seed(unittest.TestCase):
    def setUp(self):
        self.data = load_seed("grapes-batch3.json")
        self.by_id = {v["id"]: v for v in self.data["varieties"]}

    def test_fourteen_varieties_present(self):
        self.assertEqual(len(self.data["varieties"]), 14)
        for gid in BATCH_IDS:
            self.assertIn(gid, self.by_id, gid)

    def test_all_verified_with_evidence(self):
        for gid in BATCH_IDS:
            v = self.by_id[gid]
            self.assertEqual(v["verification_status"], "verified", gid)
            self.assertTrue(v.get("verification_evidence"), gid)
            self.assertIn("2026-12-18", v["verification_evidence"], gid)

    def test_vivc_blocks_wellformed_or_disclosed_null(self):
        for gid in BATCH_IDS:
            vivc = self.by_id[gid].get("vivc")
            if vivc is None:
                # VIVC miss must be disclosed in the evidence field.
                ev = self.by_id[gid]["verification_evidence"]
                self.assertIn("VIVC", ev, f"{gid} null vivc without disclosure")
                continue
            self.assertIsInstance(vivc["number"], int)
            self.assertTrue(vivc["prime_name"])
            self.assertIn("vivc.de", vivc["url"])
            self.assertEqual(vivc["accessed"], "2026-12-18")
            if vivc.get("pedigree_markers") == "未记录":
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
            "aglianico": ("full", "high", "high"),   # full-bodied, firm tannins, high acidity
            "verdicchio": (None, None, "high"),      # noticeably high acidity
            "silvaner": (None, None, "high"),        # It has high acidity
            "mourvedre": ("medium", "high", None),   # medium body structure; very tannic
        }
        for gid, (body, tannin, acidity) in expect.items():
            flavor = _flavor(self.by_id[gid])
            if body is not None:
                self.assertEqual(_normalize_level(flavor.get("body"), kind="body"), body, gid)
            if tannin is not None:
                self.assertEqual(_normalize_level(flavor.get("tannin"), kind="tannin"), tannin, gid)
            if acidity is not None:
                self.assertEqual(_normalize_level(flavor.get("acidity"), kind="acidity"), acidity, gid)

    def test_undetermined_levels_stay_neutral(self):
        # Dolcetto's article gives a disjunctive range (moderate or decidedly
        # low) -> engine must keep the neutral default, not force a level.
        flavor = _flavor(self.by_id["dolcetto"])
        self.assertEqual(_normalize_level(flavor.get("acidity"), kind="acidity"), "medium")
        # Zinfandel/Negroamaro/etc. have no explicit levels in the articles.
        for gid in ("negroamaro", "zinfandel", "rondinella", "xarello"):
            flavor = _flavor(self.by_id[gid])
            self.assertEqual(_normalize_level(flavor.get("tannin"), kind="tannin"), "medium", gid)

    def test_disclosure_constraints(self):
        # Nerello Cappuccio: VIVC miss disclosed, null vivc (Xinomavro precedent).
        nc = self.by_id["nerello-cappuccio"]
        self.assertIsNone(nc["vivc"])
        ev = nc["verification_evidence"]
        self.assertIn("NERELLO CAPPUCCIO", ev)
        self.assertIn("CAPPUCCIO #42229", ev)  # identity-unconfirmed record named
        # Mourvèdre: VIVC leitname substitution (MONASTRELL) disclosed.
        self.assertEqual(self.by_id["mourvedre"]["vivc"]["prime_name"], "MONASTRELL")
        self.assertIn("MOURVEDRE", self.by_id["mourvedre"]["vivc"]["note"])
        # Zinfandel: VIVC leitname PRIMITIVO + ZINFANDEL search miss disclosed.
        self.assertEqual(self.by_id["zinfandel"]["vivc"]["prime_name"], "PRIMITIVO")
        self.assertIn("ZINFANDEL", self.by_id["zinfandel"]["vivc"]["note"])
        # Silvaner: BLAU mutation record + origin-country disclosure.
        note = self.by_id["silvaner"]["vivc"]["note"]
        self.assertIn("SILVANER BLAU", note)
        self.assertIn("AUSTRIA", note)

    def test_naming_triangle_synonyms(self):
        # The three naming triangles must carry their synonyms.
        self.assertIn("Primitivo（意大利语境）", self.by_id["zinfandel"]["synonyms"])
        syn = self.by_id["mourvedre"]["synonyms"]
        self.assertTrue(any("Monastrell" in s for s in syn))
        syn = self.by_id["macabeo"]["synonyms"]
        self.assertTrue(any("Viura" in s for s in syn))
        syn = self.by_id["vermentino"]["synonyms"]
        self.assertTrue(any("Rolle" in s for s in syn))


class TestSynonymResolution(unittest.TestCase):
    """The exact seed reference strings must resolve via the real matcher."""

    def setUp(self):
        self.index = load_grape_data_id_map()

    def test_seed_references_resolve(self):
        cases = {
            "Aglianico": "aglianico",
            "Dolcetto": "dolcetto",
            "Primitivo": "zinfandel",          # naming triangle
            "Negroamaro": "negroamaro",
            "Verdicchio": "verdicchio",
            "Cortese": "cortese",
            "Fiano": "fiano",
            "Rondinella": "rondinella",
            "Nerello Cappuccio": "nerello-cappuccio",
            "Vermentino": "vermentino",
            "Rolle (Vermentino)": "vermentino",  # synonym resolution
            "Mourvèdre": "mourvedre",
            "Monastrell": "mourvedre",           # naming triangle
            "Macabeo (Macabeu)": "macabeo",
            "Viura": "macabeo",                  # naming triangle
            "Xarel·lo": "xarello",
            "Silvaner": "silvaner",
            "Zinfandel": "zinfandel",
        }
        for ref, gid in cases.items():
            m = _match_grape_by_name(ref, self.index)
            self.assertIsNotNone(m, ref)
        # Naming-triangle fingerprints pin which entity family resolves:
        # the matcher returns a profile projection (no id), so assert the
        # distinctive structural/color fingerprint of the expected target.
        fp = {
            "Primitivo": ("red", "medium"),      # zinfandel
            "Monastrell": ("red", None),         # mourvedre: tannin high below
            "Viura": ("white", None),            # macabeo
            "Rolle (Vermentino)": ("white", None),  # vermentino
        }
        self.assertEqual(_match_grape_by_name("Monastrell", self.index)["tannin"], "high")
        for ref, (color, _body) in fp.items():
            m = _match_grape_by_name(ref, self.index)
            self.assertEqual(m["color"], color, f"{ref} -> {gid} color")

    def test_canonical_names_resolve(self):
        data = load_seed("grapes-batch3.json")
        for v in data["varieties"]:
            self.assertIsNotNone(
                _match_grape_by_name(v["en"], self.index), f"canonical {v['en']}"
            )


class TestSommelierExportIntegration(unittest.TestCase):
    def setUp(self):
        self.data = load_seed("sommelier-candidates.json")
        self.grape_ids = {g["id"] for g in self.data["grapes"]}

    def test_all_fourteen_exported(self):
        for gid in BATCH_IDS:
            self.assertIn(gid, self.grape_ids, gid)

    def test_grape_count(self):
        # 68 after batch 2; +14 this batch.
        self.assertGreaterEqual(len(self.data["grapes"]), 82)


class TestLoaderRegistration(unittest.TestCase):
    def test_data_ts_registers_batch3_file(self):
        src = (ROOT / "apps" / "site" / "src" / "lib" / "data.ts").read_text(encoding="utf-8")
        self.assertIn("grapes-batch3.json", src)


if __name__ == "__main__":
    unittest.main()
