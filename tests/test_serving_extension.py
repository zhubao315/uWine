"""R12 serving-temperature backfill acceptance tests (2026-12-18).

Covers:
- grapes-serving-ext.json structure: only 2 entries (the only grapes with explicit
  serving statements in saved Wikipedia extracts).
- Every entry cites the Wikipedia source sentence.
- No fabricated temperatures: entries must not overlap deep serving_temp.
- Identity verification: terrano ext applies to the Terrano (Slovene: Teran) entity,
  NOT the Croatian Istrian Teran (documented name collision in the source article).
"""

import json
import re
import unittest
from pathlib import Path

SEED = Path(__file__).resolve().parents[1] / "data" / "seed"


class ServingExtStructureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads((SEED / "grapes-serving-ext.json").read_text(encoding="utf-8"))
        cls.entries = {k: v for k, v in cls.data.items() if k != "_meta"}

    def test_exactly_two_entries(self):
        # Exhaustive scan of all saved extracts found only posip + teran with
        # explicit serving statements. Any future entry needs a new source scan.
        self.assertEqual(len(self.entries), 2)

    def test_expected_ids(self):
        self.assertEqual(set(self.entries.keys()), {"posip", "terrano"})

    def test_every_entry_cites_wikipedia(self):
        for gid, entry in self.entries.items():
            st = entry.get("serving_temp", "")
            self.assertTrue(st, f"{gid}: missing serving_temp")
            self.assertIn("Wikipedia", st, f"{gid}: no Wikipedia citation")

    def test_temperatures_are_plausible_ranges(self):
        for gid, entry in self.entries.items():
            st = entry["serving_temp"]
            # Must contain a temperature pattern (N–M℃ or N℃)
            self.assertRegex(st, r"\d{1,2}\s*[–-]\s*\d{1,2}\s*℃|\d{1,2}℃", f"{gid}: no temp range")

    def test_no_overlap_with_deep_serving(self):
        deep = json.loads((SEED / "grapes-deep.json").read_text(encoding="utf-8")).get("deep", {})
        overlap = set(deep.keys()) & {k for k in self.entries if deep.get(k, {}).get("serving_temp")}
        self.assertEqual(overlap, set(), f"ext overlaps deep serving_temp: {overlap}")


class ServingExtIdentityTests(unittest.TestCase):
    def test_terrano_is_slovene_teran_not_croatian(self):
        # The Wikipedia article explicitly warns about the name collision:
        # "not to be confused with a completely different grape variety also
        # called Teran, which is indigenous to the Croatian part of the Istrian
        # peninsula". The ext must apply to terrano (Slovene), and the seed
        # origin field must reflect the Slovene/Italian identity.
        found = False
        for f in SEED.glob("grapes*.json"):
            if f.name == "grapes-serving-ext.json":
                continue
            try:
                d = json.loads(f.read_text(encoding="utf-8"))
            except Exception:
                continue
            for v in d.get("varieties", []):
                if v["id"] == "terrano":
                    found = True
                    origin = v.get("origin", "")
                    self.assertIn("斯洛文尼亚", origin, "terrano origin must be Slovene")
        self.assertTrue(found, "terrano not found in grape seeds")


if __name__ == "__main__":
    unittest.main()
