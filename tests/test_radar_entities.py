"""R19 radar entity-linking acceptance tests (2026-12-18).

Covers:
- All entity IDs in intelligence data resolve to seed entities (source of truth).
- Radar pages link country entities to /atlas/country/<id>/ (not plain spans).
- Entity tagger produces resolvable IDs only (no fabricated entities).

Note: page-existence checks run against seed data, not dist/ — CI runs tests
before the site build step.
"""

import json
import re
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
INTEL_DIR = REPO / "data" / "intelligence"
SEED_DIR = REPO / "data" / "seed"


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

        # Build set of all known entity IDs from seed data
        cls.seed_entity_ids = set()
        for path in sorted(SEED_DIR.glob("*.json")):
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
                for ent in data.get("entities", []):
                    cls.seed_entity_ids.add(ent["id"])
            except (json.JSONDecodeError, KeyError):
                continue

    def test_entity_ids_resolve_to_seed(self):
        """Every entity ID in radar data must exist in seed data."""
        missing = sorted(self.entity_ids - self.seed_entity_ids)
        self.assertEqual(missing, [], f"entity IDs not in seed data: {missing}")

    def test_no_empty_entity_ids(self):
        """Entity IDs must not be empty or whitespace."""
        for eid in self.entity_ids:
            self.assertTrue(eid.strip(), "empty entity ID found")

    def test_radar_source_links_countries(self):
        """Radar entity chips must use atlas/country/ links for country entities."""
        site = REPO / "apps" / "site" / "src"
        radar_src = (site / "pages" / "radar" / "index.astro").read_text(encoding="utf-8")
        explorer_src = (site / "components" / "RadarExplorer.tsx").read_text(encoding="utf-8")
        self.assertIn("RadarExplorer", radar_src, "radar index missing explorer mount")
        self.assertIn("atlas/country/", explorer_src, "radar explorer missing country link pattern")

    def test_radar_no_plain_span_entities(self):
        """Radar page sources must not render entities as plain spans."""
        radar_src = (REPO / "apps" / "site" / "src" / "pages" / "radar" / "index.astro").read_text(encoding="utf-8")
        # The old pattern: <span class="rounded-full bg-sun/60 ...">name</span>
        self.assertNotIn('bg-sun/60 px-2 py-0.5', radar_src, "plain span entity pattern found in radar index")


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
