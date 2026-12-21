"""Tests for country flags on the Atlas country browser."""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "apps" / "site" / "src"
CODES = ROOT / "data" / "curated" / "country-codes.json"
LIB = SITE / "lib" / "country-flag.ts"
INDEX = SITE / "pages" / "atlas" / "index.astro"
COUNTRY = SITE / "pages" / "atlas" / "country" / "[id].astro"
DIST = ROOT / "apps" / "site" / "dist"


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def seed_country_ids() -> set[str]:
    ids: set[str] = set()
    for pattern in ("regions*.json", "appellations*.json"):
        for path in (ROOT / "data" / "seed").glob(pattern):
            for entity in json.loads(path.read_text(encoding="utf-8")).get("entities", []):
                if entity.get("entity_type") == "country":
                    ids.add(entity["id"])
    return ids


class TestCountryCodes(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(CODES.read_text(encoding="utf-8"))
        self.codes = self.data["codes"]

    def test_covers_exactly_the_seeded_countries(self):
        self.assertEqual(set(self.codes), seed_country_ids())
        self.assertEqual(len(self.codes), 26)

    def test_codes_are_valid_and_unique(self):
        for code in self.codes.values():
            self.assertRegex(code, r"^[A-Z]{2}$")
        self.assertEqual(len(set(self.codes.values())), len(self.codes))

    def test_meta_states_the_limit(self):
        self.assertIn("不是政治边界声明", self.data["meta"]["note"])
        self.assertEqual(self.data["meta"]["source"], "ISO 3166-1 alpha-2")

    def test_library_uses_regional_indicators(self):
        lib = read(LIB)
        self.assertIn("0x1f1e6", lib)
        self.assertIn("degrade to readable text", lib)
        self.assertIn("flagEmoji", lib)
        self.assertNotIn("fetch(", lib)


class TestAtlasRendering(unittest.TestCase):
    def test_index_renders_flags_decoratively(self):
        source = read(INDEX)
        self.assertIn("countryFlag(countryCodes, g.country.id)", source)
        self.assertIn("data-country-flag=", source)
        self.assertIn('aria-hidden="true"', source)

    def test_country_page_renders_flag(self):
        source = read(COUNTRY)
        self.assertIn("countryFlag(countryCodes, country.id)", source)
        self.assertIn("data-country-flag=", source)

    def test_no_external_flag_images(self):
        for source in (read(INDEX), read(COUNTRY), read(LIB)):
            for forbidden in ("flagcdn", "flag-icon", "flagpedia", "flags/", "/flags"):
                self.assertNotIn(forbidden, source)
            self.assertNotRegex(source, r"<img[^>]*country-flag")

    def test_built_pages(self):
        if not DIST.exists():
            self.skipTest("site build not present")
        codes = json.loads(CODES.read_text(encoding="utf-8"))["codes"]
        html = (DIST / "atlas" / "index.html").read_text(encoding="utf-8")
        found = re.findall(r'data-country-flag="([A-Z]*)?"', html)
        self.assertEqual(len(found), 26)
        self.assertTrue(set(found) <= set(codes.values()))
        france = (DIST / "atlas" / "country" / "country-france" / "index.html").read_text(encoding="utf-8")
        self.assertIn('data-country-flag="FR"', france)


if __name__ == "__main__":
    unittest.main()
