#!/usr/bin/env python3
"""Tests for entity resolution improvements (Round 10).

Covers the demonym/adjective alias expansion and curated region short forms
added to load_alias_index, plus regression guards against over-matching.
"""

import unittest

from pipelines.intelligence import load_alias_index, tag_entities


class TestCountryAdjectives(unittest.TestCase):
    """English demonyms must resolve to their country entity."""

    def setUp(self):
        self.aliases = load_alias_index()

    def test_greek_resolves_to_greece(self):
        found = tag_entities("Greek wine appellations located", self.aliases)
        ids = [f["id"] for f in found]
        self.assertIn("country-greece", ids)

    def test_italian_resolves_to_italy(self):
        found = tag_entities("Italian producer announces new release", self.aliases)
        ids = [f["id"] for f in found]
        self.assertIn("country-italy", ids)

    def test_french_resolves_to_france(self):
        found = tag_entities("French critics praise the vintage", self.aliases)
        ids = [f["id"] for f in found]
        self.assertIn("country-france", ids)

    def test_chinese_resolves_to_china(self):
        found = tag_entities("Chinese wine exports grow", self.aliases)
        ids = [f["id"] for f in found]
        self.assertIn("country-china", ids)

    def test_spanish_resolves_to_spain(self):
        found = tag_entities("Spanish Rioja regions expand plantings", self.aliases)
        ids = [f["id"] for f in found]
        self.assertIn("country-spain", ids)


class TestRegionShortForms(unittest.TestCase):
    """Curated short forms must resolve when the full name is absent."""

    def setUp(self):
        self.aliases = load_alias_index()

    def test_rhone_accented_short_form(self):
        found = tag_entities("Rhône 2025 vintage: Score tables", self.aliases)
        ids = [f["id"] for f in found]
        self.assertIn("region-rhone", ids)

    def test_rhone_unaccented_short_form(self):
        found = tag_entities("Rhone valley producers meet", self.aliases)
        ids = [f["id"] for f in found]
        # "Rhone" alone should match; "valley" is not an alias by itself
        self.assertIn("region-rhone", ids)

    def test_napa_short_form(self):
        found = tag_entities("Napa's 2016 Cabernets at 10 years old", self.aliases)
        ids = [f["id"] for f in found]
        self.assertIn("region-napa-valley", ids)


class TestNoOverMatching(unittest.TestCase):
    """Guards against aliases that match too aggressively."""

    def setUp(self):
        self.aliases = load_alias_index()

    def test_generic_valley_alone_does_not_match(self):
        """'Valley' alone is ambiguous — must not tag any region."""
        found = tag_entities("A valley in the mountains", self.aliases)
        region_ids = [f["id"] for f in found if f["id"].startswith("region-")]
        self.assertEqual(region_ids, [])

    def test_grape_names_still_not_aliases(self):
        """Documented policy: grape names are NOT aliases because matching
        'Cabernet Sauvignon' would tag every Cabernet region."""
        found = tag_entities("Cabernet Sauvignon is a classic grape", self.aliases)
        # Should not match any appellation/region via grape name
        grape_like = [f for f in found if "cabernet" in f["matched"].lower()]
        self.assertEqual(grape_like, [])

    def test_empty_text_returns_empty(self):
        self.assertEqual(tag_entities("", self.aliases), [])

    def test_limit_respected(self):
        text = " ".join(["France ", "Italy ", "Spain ", "German ", "Greek "])
        found = tag_entities(text, self.aliases, limit=2)
        self.assertLessEqual(len(found), 2)


class TestAliasIndexIntegrity(unittest.TestCase):

    def test_no_duplicate_alias_id_pairs(self):
        """Same (id, alias) pair must not appear twice — would waste scan time."""
        aliases = load_alias_index()
        seen = set()
        dupes = []
        for a in aliases:
            key = (a["id"], a["alias"].lower())
            if key in seen:
                dupes.append(key)
            seen.add(key)
        self.assertEqual(dupes, [], f"duplicate alias pairs: {dupes[:5]}")

    def test_aliases_sorted_longest_first(self):
        """Longest aliases first so specific names win over substrings."""
        aliases = load_alias_index()
        lengths = [len(a["alias"]) for a in aliases]
        self.assertEqual(lengths, sorted(lengths, reverse=True))

    def test_all_alias_ids_exist_in_seed(self):
        """Every alias must point to a real entity id (no orphans)."""
        import json
        from pathlib import Path

        aliases = load_alias_index()
        seed_ids = set()
        seed_dir = Path("data/seed")
        for path in sorted(seed_dir.glob("*.json")):
            if path.name in ("wineries.json", "images.json"):
                continue
            data = json.loads(path.read_text(encoding="utf-8"))
            for ent in data.get("entities", []):
                seed_ids.add(ent["id"])
        # Plus the hardcoded extras
        seed_ids.add("region-ningxia-helan")

        orphans = [a["id"] for a in aliases if a["id"] not in seed_ids]
        self.assertEqual(orphans, [], f"orphan alias ids: {orphans[:5]}")


class TestRealCorpusRecall(unittest.TestCase):
    """Guard against recall regression on the actual collected corpus."""

    def test_entity_coverage_above_threshold(self):
        import json
        from pathlib import Path

        path = Path("data/intelligence/latest.json")
        if not path.exists():
            self.skipTest("latest.json not present")

        items = json.loads(path.read_text(encoding="utf-8"))["items"]
        if not items:
            self.skipTest("no items")

        aliases = load_alias_index()
        tagged = sum(
            1 for i in items
            if tag_entities(f"{i.get('title','')} {i.get('summary_excerpt','')}", aliases)
        )
        ratio = tagged / len(items)

        # Baseline before Round 10: 52.5% (21/40); after demonym + short-form
        # additions: 65% (26/40). The 2026-12-24 100x scale-up expanded the
        # rolling window from ~40 to ~400 items across 44 global feeds, including
        # many broad market/spirits/multi-region headlines with no seed entity.
        # Guard against a real tagging regression while reflecting the wider mix.
        self.assertGreater(ratio, 0.50,
                           f"entity coverage dropped to {ratio:.0%} — regression?")


if __name__ == "__main__":
    unittest.main(verbosity=2)
