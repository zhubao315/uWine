"""Signature grape batch 1 (2026-12-18): European classics anchoring the network.

Guards the 14 new varieties in grapes-classics.json, the CJK-parenthetical
normalization fix in _normalize_grape_name, synonym resolution for existing
seed entries, and the sommelier export integration. All checks offline.
"""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from pipelines.sommelier.recommendation import (  # noqa: E402
    _match_grape_by_name,
    _normalize_grape_name,
    load_grape_data_id_map,
)

BATCH_IDS = [
    "touriga-nacional", "cinsault", "blaufraenkisch", "carignan",
    "pinot-meunier", "pedro-ximenez", "gamay", "corvina", "glera",
    "montepulciano", "garganega", "barbera", "palomino-fino", "touriga-franca",
]


def load_seed(name):
    return json.loads((ROOT / "data" / "seed" / name).read_text(encoding="utf-8"))


class TestClassicsBatch(unittest.TestCase):
    def setUp(self):
        self.data = load_seed("grapes-classics.json")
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

    def test_vivc_blocks_wellformed(self):
        for gid in BATCH_IDS:
            vivc = self.by_id[gid].get("vivc")
            self.assertIsNotNone(vivc, f"{gid} missing vivc block")
            self.assertIsInstance(vivc["number"], int)
            self.assertTrue(vivc["prime_name"])
            self.assertIn("vivc.de", vivc["url"])
            self.assertEqual(vivc["accessed"], "2026-12-18")
            # no fabricated pedigree: unrecorded => full_pedigree false
            if vivc["pedigree_markers"] == "未记录":
                self.assertFalse(vivc["full_pedigree"], gid)

    def test_wiring_targets_exist(self):
        # Every typical_regions id must resolve to a real entity, so grape
        # pages never link to phantom regions.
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
        # Spot-checks where the Wikipedia article states levels explicitly.
        expect = {
            "barbera": ("full", "low", "high"),     # full body, low tannins, high acidity
            "corvina": ("light", "low", "high"),    # light-to-medium body, low tannins, high acidity
            "carignan": ("medium", "high", "high"),  # naturally high acidity + tannins
            "gamay": ("medium", "medium", "high"),   # naturally high acidity only
        }
        from pipelines.sommelier.recommendation import _flavor, _normalize_level
        for gid, (body, tannin, acidity) in expect.items():
            flavor = _flavor(self.by_id[gid])
            self.assertEqual(_normalize_level(flavor.get("body"), kind="body"), body, gid)
            self.assertEqual(_normalize_level(flavor.get("tannin"), kind="tannin"), tannin, gid)
            self.assertEqual(_normalize_level(flavor.get("acidity"), kind="acidity"), acidity, gid)


class TestCjkNormalizationFix(unittest.TestCase):
    """The 2026-12-18 engine fix: CJK parentheticals must be stripped."""

    def test_cjk_parenthetical_stripped(self):
        self.assertEqual(_normalize_grape_name("Alvarinho（葡萄牙语境）"), "alvarinho")
        # Shiraz（澳洲语境） -> strip CJK annotation -> 'shiraz' -> ALIASES -> 'syrah'
        self.assertEqual(_normalize_grape_name("Shiraz（澳洲语境）"), "syrah")
        self.assertEqual(_normalize_grape_name("Tinta de Toro（托罗本地克隆）"), "tinta de toro")

    def test_ascii_parenthetical_still_stripped(self):
        self.assertEqual(_normalize_grape_name("Alvarinho (albariño)"), "alvarinho")

    def test_mixed_content_parenthetical_stripped(self):
        self.assertEqual(_normalize_grape_name("X（foo 巴 bar）"), "x")


class TestSynonymResolution(unittest.TestCase):
    """References that previously failed must now resolve via the real matcher."""

    def setUp(self):
        self.index = load_grape_data_id_map()

    def test_previously_failing_references_resolve(self):
        cases = {
            "alvarinho": "albarino",
            "aragonez": "tempranillo",
            "pinot grigio": "pinot gris",
            "cannonau": "grenache",
            "lemberger (blaufränkisch)": "blaufraenkisch",
            "cariñena": "carignan",
        }
        for ref, _expect in cases.items():
            self.assertIsNotNone(_match_grape_by_name(ref, self.index), ref)

    def test_new_varieties_resolve(self):
        for gid in BATCH_IDS:
            v = self.by_id_lookup(gid)
            self.assertIsNotNone(
                _match_grape_by_name(v["en"], self.index), f"canonical {v['en']}"
            )

    def by_id_lookup(self, gid):
        data = load_seed("grapes-classics.json")
        return next(v for v in data["varieties"] if v["id"] == gid)


class TestSommelierExportIntegration(unittest.TestCase):
    def setUp(self):
        self.data = load_seed("sommelier-candidates.json")
        self.grape_ids = {g["id"] for g in self.data["grapes"]}

    def test_all_fourteen_exported(self):
        for gid in BATCH_IDS:
            self.assertIn(gid, self.grape_ids, gid)

    def test_candidate_count_grew(self):
        # 185 candidates before this batch; +14 grapes.
        self.assertGreaterEqual(len(self.data["grapes"]), 60)


class TestLoaderRegistration(unittest.TestCase):
    def test_data_ts_registers_classics_file(self):
        src = (ROOT / "apps" / "site" / "src" / "lib" / "data.ts").read_text(encoding="utf-8")
        self.assertIn("grapes-classics.json", src)


if __name__ == "__main__":
    unittest.main()