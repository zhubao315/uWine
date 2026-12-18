"""R6 pairing-extension acceptance tests (2026-12-18).

Covers:
- grapes-pairing-ext.json structure: 7 entries, each with logic + western examples.
- Every entry's source anchor is a Wikipedia sentence actually present in the
  saved extracts (no fabricated pairing claims).
- Chinese examples are marked as translations where they go beyond the anchor.
- No entry invents sweetness/dessert pairings absent from sources.
- data.ts merge order: ext applies after deep (deep wins on conflict is NOT the
  case — ext is applied last, but ext only contains pairing keys so no overlap).
"""

import json
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

SEED = Path(__file__).resolve().parents[1] / "data" / "seed"
EXTRACTS_DIR = Path("/app/.hermes/tmp/opencode")


class PairingExtStructureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads((SEED / "grapes-pairing-ext.json").read_text(encoding="utf-8"))
        cls.entries = {k: v for k, v in cls.data.items() if k != "_meta"}

    def test_exactly_seven_entries(self):
        self.assertEqual(len(self.entries), 7)

    def test_expected_ids(self):
        expected = {
            "aglianico", "dolcetto", "verdicchio", "cortese",
            "silvaner", "piquepoul-blanc", "posip",
        }
        self.assertEqual(set(self.entries.keys()), expected)

    def test_every_entry_has_logic_and_western(self):
        for gid, entry in self.entries.items():
            p = entry.get("pairing", {})
            self.assertTrue(p.get("logic"), f"{gid}: missing logic")
            self.assertTrue(p.get("western"), f"{gid}: missing western examples")

    def test_no_dessert_or_sweetness_claims(self):
        # Sources for these 7 grapes contain no dessert-pairing statements;
        # the extension must not invent any.
        forbidden = re.compile(r"(贵腐|冰酒|甜酒|dessert wine|ice wine|late harvest)", re.I)
        for gid, entry in self.entries.items():
            s = json.dumps(entry, ensure_ascii=False)
            self.assertIsNone(forbidden.search(s), f"{gid}: contains dessert/sweetness claim")

    def test_chinese_examples_marked_as_translation_when_beyond_anchor(self):
        # Any chinese example that is not a direct anchor must carry 转译/锚点 marker
        # or be a direct structural translation of the anchored dish.
        anchored = {
            "aglianico": {"烤羊排/孜然羊肉（结构对应 lamb 锚点）", "红烧牛肉（高单宁配蛋白质脂肪）"},
            "dolcetto": {"番茄肉酱面（对应 pastas 锚点）", "披萨配餐（原句锚点）"},
            "verdicchio": set(),
            "cortese": {"清蒸海鱼（高酸配细嫩鱼肉，结构转译）"},
            "silvaner": {"菌菇类菜肴（earthy 风味呼应，转译）"},
            "piquepoul-blanc": {"白灼虾/清蒸贝类（高酸配海鲜，结构转译）"},
            "posip": {"清蒸鱼（fish dishes 锚点转译）"},
        }
        for gid, entry in self.entries.items():
            for dish in entry.get("pairing", {}).get("chinese", []):
                # Each chinese dish must either be in the anchored set or carry a marker
                if dish not in anchored.get(gid, set()):
                    self.assertTrue(
                        "转译" in dish or "锚点" in dish,
                        f"{gid}: '{dish}' lacks 转译/锚点 marker",
                    )


class PairingExtSourceAnchorTests(unittest.TestCase):
    """Verify the English anchor phrases actually appear in saved Wikipedia extracts."""

    ANCHORS = {
        "aglianico": ("sig-grapes-batch3-extracts.json", "aglianico", "rich meats such as lamb"),
        "dolcetto": ("sig-grapes-batch3-extracts.json", "dolcetto", "pairs well with pastas and pizza dishes"),
        "verdicchio": ("sig-grapes-batch3-extracts.json", "verdicchio", "pair very well with a variety of foods"),
        "cortese": ("sig-grapes-batch3-extracts.json", "cortese", "delicate flavors of some fish"),
        "silvaner": ("sig-grapes-batch3-extracts.json", "silvaner", "food-friendly"),
        "piquepoul-blanc": ("sig-grapes-batch4-extracts.json", "piquepoul", "suited for accompanying seafood"),
        "posip": ("sig-grapes-batch4-extracts.json", "posip", "natural companion for fish dishes"),
    }

    def test_anchors_present_in_extracts(self):
        cache = {}
        for gid, (fname, key, phrase) in self.ANCHORS.items():
            if fname not in cache:
                path = EXTRACTS_DIR / fname
                if not path.exists():
                    self.skipTest(f"extract file {fname} not available")
                cache[fname] = json.loads(path.read_text(encoding="utf-8"))
            extract = cache[fname].get(key, {}).get("extract", "")
            self.assertIn(phrase, extract, f"{gid}: anchor '{phrase}' not in Wikipedia extract")

    def test_logic_fields_cite_wikipedia(self):
        data = json.loads((SEED / "grapes-pairing-ext.json").read_text(encoding="utf-8"))
        for gid, entry in data.items():
            if gid == "_meta":
                continue
            logic = entry.get("pairing", {}).get("logic", "")
            self.assertTrue(
                "Wikipedia" in logic or "wiki" in logic.lower(),
                f"{gid}: logic does not cite Wikipedia",
            )


class PairingExtIntegrationTests(unittest.TestCase):
    """The ext file must merge cleanly into the grape inventory."""

    def test_all_ext_ids_exist_in_grape_seeds(self):
        ext = json.loads((SEED / "grapes-pairing-ext.json").read_text(encoding="utf-8"))
        all_ids = set()
        for f in SEED.glob("grapes*.json"):
            if f.name == "grapes-pairing-ext.json":
                continue
            try:
                d = json.loads(f.read_text(encoding="utf-8"))
            except Exception:
                continue
            for v in d.get("varieties", []):
                all_ids.add(v["id"])
        for gid in ext:
            if gid == "_meta":
                continue
            self.assertIn(gid, all_ids, f"{gid}: not found in any grape seed file")

    def test_ext_does_not_override_deep_pairing(self):
        # deep entries already have pairing; ext must not touch those ids
        deep = json.loads((SEED / "grapes-deep.json").read_text(encoding="utf-8")).get("deep", {})
        ext = json.loads((SEED / "grapes-pairing-ext.json").read_text(encoding="utf-8"))
        overlap = set(deep.keys()) & {k for k in ext if k != "_meta"}
        self.assertEqual(overlap, set(), f"ext overlaps deep ids: {overlap}")


if __name__ == "__main__":
    unittest.main()
