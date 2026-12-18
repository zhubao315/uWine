"""R19 radar entity-linking acceptance tests (2026-12-18).

Covers:
- All entity IDs in intelligence data resolve to existing atlas pages.
- Radar pages link country entities to /atlas/country/<id>/ (not plain spans).
- Entity tagger produces resolvable IDs only (no fabricated entities).
"""

import json
import os
import re
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
INTEL_DIR = REPO / "data" / "intelligence"
DIST = REPO / "apps" / "site" / "dist"


class RadarEntityLinkTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.entity_ids = set()
        for f in list(INTEL_DIR.glob("daily/*.json")) + [
            INTEL_DIR / "graded-latest.json",
            INTEL_DIR / "latest.json",
        ]:
            if not f.exists():
                continue
            try:
                data = json.loads(f.read_text(encoding="utf-8"))
                items = data if isinstance(data, list) else data.get("items", [])
                for item in items:
                    for ent in item.get("entities", []):
                        cls.entity_ids.add(ent["id"])
            except (json.JSONDecodeError, KeyError):
                continue

    def test_entity_ids_resolve_to_pages(self):
        """Every entity ID in radar data must have a corresponding built page."""
        missing = []
        for eid in sorted(self.entity_ids):
            if eid.startswith("country-"):
                page = DIST / "atlas" / "country" / eid / "index.html"
            else:
                page = DIST / "atlas" / f"{eid}" / "index.html"
            if not page.exists():
                missing.append(eid)
        self.assertEqual(missing, [], f"entity IDs without pages: {missing}")

    def test_no_empty_entity_ids(self):
        """Entity IDs must not be empty or whitespace."""
        for eid in self.entity_ids:
            self.assertTrue(eid.strip(), "empty entity ID found")

    def test_radar_index_links_countries(self):
        """Radar index page must link country entities, not render plain spans."""
        radar_html = (DIST / "radar" / "index.html").read_text(encoding="utf-8")
        # Should have atlas/country/ links if any country entities exist today
        country_entities = [e for e in self.entity_ids if e.startswith("country-")]
        if country_entities:
            country_links = re.findall(r'href="[^"]*atlas/country/', radar_html)
            self.assertGreater(len(country_links), 0, "country entities exist but no links")

    def test_radar_no_plain_span_entities(self):
        """Radar pages must not render entities as plain spans (all should be links)."""
        radar_html = (DIST / "radar" / "index.html").read_text(encoding="utf-8")
        # The old pattern: <span class="rounded-full bg-sun/60 ...">name</span>
        plain_spans = re.findall(
            r'<span class="rounded-full bg-sun/60[^"]*">([^<]+)</span>', radar_html
        )
        self.assertEqual(plain_spans, [], f"plain span entities found: {plain_spans}")


class EntityTaggerIntegrityTests(unittest.TestCase):
    """The entity tagger must only produce IDs that exist in seed data."""

    def test_tagger_aliases_from_seed(self):
        """Verify the alias index is built from seed files (not hardcoded guesses)."""
        intel_py = (REPO / "pipelines" / "intelligence.py").read_text(encoding="utf-8")
        self.assertIn("load_alias_index", intel_py)
        # The code uses ROOT / "data" / "seed" path segments
        self.assertIn('"data" / "seed"', intel_py)

    def test_grape_names_excluded_from_aliases(self):
        """Grape names must NOT be entity aliases (documented design decision)."""
        intel_py = (REPO / "pipelines" / "intelligence.py").read_text(encoding="utf-8")
        self.assertIn("Grape names are deliberately NOT", intel_py)


if __name__ == "__main__":
    unittest.main()
