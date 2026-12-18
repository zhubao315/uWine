"""R9 head-appellation terroir backfill acceptance tests (2026-12-18).

Covers:
- regions-terroir-ext.json structure: 4 entries, each with terroir.{climate,soil,terrain,human}.
- Every non-待核 field cites a Wikipedia anchor.
- 待核 fields are honestly marked (Barolo soil, Chianti climate/soil).
- No fabricated geological claims (e.g. Barolo Tortonian/Serravallian soils are
  famous but absent from the cited Wikipedia article — must stay 待核).
"""

import json
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

SEED = Path(__file__).resolve().parents[1] / "data" / "seed"


class TerroirExtStructureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads((SEED / "regions-terroir-ext.json").read_text(encoding="utf-8"))
        cls.entries = {k: v for k, v in cls.data.items() if k != "_meta"}

    def test_exactly_four_entries(self):
        self.assertEqual(len(self.entries), 4)

    def test_expected_ids(self):
        expected = {
            "appellation-barolo",
            "appellation-chianti-classico",
            "appellation-rioja-alavesa",
            "appellation-medoc",
        }
        self.assertEqual(set(self.entries.keys()), expected)

    def test_every_entry_has_all_four_terroir_fields(self):
        for gid, entry in self.entries.items():
            t = entry.get("terroir", {})
            for field in ("climate", "soil", "terrain", "human"):
                self.assertTrue(t.get(field), f"{gid}: missing terroir.{field}")

    def test_non_pending_fields_cite_wikipedia(self):
        for gid, entry in self.entries.items():
            for field, value in entry.get("terroir", {}).items():
                if value.startswith("待核"):
                    continue
                self.assertTrue(
                    "Wikipedia" in value,
                    f"{gid}.terroir.{field}: non-待核 field lacks Wikipedia citation",
                )

    def test_pending_fields_explain_why(self):
        # 待核 must not be bare — it should say what the source lacks
        for gid, entry in self.entries.items():
            for field, value in entry.get("terroir", {}).items():
                if value.startswith("待核"):
                    self.assertGreater(len(value), 10, f"{gid}.terroir.{field}: bare 待核")

    def test_no_fabricated_geology_for_barolo(self):
        # Barolo's famous Tortonian/Serravallian marl soils are NOT in the cited
        # Wikipedia article — the field must remain 待核, not invented.
        soil = self.entries["appellation-barolo"]["terroir"]["soil"]
        self.assertTrue(soil.startswith("待核"))
        for forbidden in ("Tortonian", "Serravallian", "石灰岩黏土", "marl"):
            self.assertNotIn(forbidden, soil)


class TerroirExtIntegrationTests(unittest.TestCase):
    def test_all_ext_ids_exist_in_region_seeds(self):
        ext = json.loads((SEED / "regions-terroir-ext.json").read_text(encoding="utf-8"))
        region_ids = set()
        for f in SEED.glob("*.json"):
            if any(s in f.name for s in ("sommelier", "wineries", "images", "grapes")):
                continue
            try:
                d = json.loads(f.read_text(encoding="utf-8"))
            except Exception:
                continue
            for e in d.get("entities", []):
                region_ids.add(e["id"])
        for gid in ext:
            if gid == "_meta":
                continue
            self.assertIn(gid, region_ids, f"{gid}: not found in any region seed file")

    def test_ext_does_not_conflict_with_existing_terroir(self):
        # None of the 4 target entities may already have terroir in their seed file
        ext = json.loads((SEED / "regions-terroir-ext.json").read_text(encoding="utf-8"))
        for f in SEED.glob("*.json"):
            if any(s in f.name for s in ("sommelier", "wineries", "images", "grapes")):
                continue
            try:
                d = json.loads(f.read_text(encoding="utf-8"))
            except Exception:
                continue
            for e in d.get("entities", []):
                if e["id"] in ext and e["id"] != "_meta":
                    existing = (e.get("attributes") or {}).get("terroir")
                    self.assertFalse(
                        existing, f"{e['id']}: already has terroir in {f.name} — ext would override"
                    )


if __name__ == "__main__":
    unittest.main()
