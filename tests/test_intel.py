import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from pipelines.collectors.rss import canonical_url, parse_feed  # noqa: E402
from pipelines.intelligence import content_hash, load_alias_index, tag_entities  # noqa: E402

RSS = b"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"><channel><title>Example</title>
<item><title>Bordeaux 2026 en primeur results are in</title>
<link>https://example.com/bordeaux-2026?utm_source=x</link>
<pubDate>Mon, 15 Dec 2026 08:00:00 GMT</pubDate>
<description><p>Early&eacute; impressions from Bordeaux.</p></description></item>
<item><title>No link item</title></item>
</channel></rss>"""

ATOM = b"""<?xml version="1.0" encoding="utf-8"?>
<feed xmlns="http://www.w3.org/2005/Atom">
<entry><title>Ningxia wine exports grow</title>
<link rel="alternate" href="https://example.com/ningxia"/>
<published>2026-12-15T09:00:00Z</published>
<summary>Winemakers in Ningxia report growth.</summary></entry>
</feed>"""


class TestRssParser(unittest.TestCase):
    def test_rss_parsing_skips_linkless(self):
        items = parse_feed(RSS, source_id="src-test", publisher_default="Example")
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["published_at"], "2026-12-15T08:00:00Z")
        self.assertIn("Bordeaux", items[0]["title"])
        self.assertNotIn("<p>", items[0]["excerpt"])

    def test_atom_parsing(self):
        items = parse_feed(ATOM, source_id="src-test")
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["published_at"], "2026-12-15T09:00:00Z")


class TestCanonicalAndHash(unittest.TestCase):
    def test_canonical_strips_tracking(self):
        a = canonical_url("https://Example.COM/a/b/?utm_source=x&id=1#frag")
        b = canonical_url("https://example.com/a/b?id=1")
        self.assertEqual(a, b)

    def test_content_hash_stable(self):
        self.assertEqual(
            content_hash("src-oiv", "https://x.example/a", "Title  One"),
            content_hash("src-oiv", "https://x.example/a", "title one"),
        )


class TestTagging(unittest.TestCase):
    def test_tag_entities_matches_region(self):
        aliases = load_alias_index()
        tagged = tag_entities("Bordeaux 2026 en primeur: Cabernet Sauvignon leads", aliases)
        ids = [t["id"] for t in tagged]
        self.assertIn("region-bordeaux", ids)

    def test_tag_entities_matches_chinese(self):
        aliases = load_alias_index()
        tagged = tag_entities("宁夏贺兰山东麓葡萄酒出口增长", aliases)
        ids = [t["id"] for t in tagged]
        self.assertIn("region-ningxia-helan", ids)


class TestTranslation(unittest.TestCase):
    def test_enrich_with_fake_translator(self):
        from pipelines.translation import enrich_items

        items = [{
            "item_id": "intel-0000000000000000", "source_id": "src-decanter",
            "publisher": "Decanter", "title": "Bordeaux releases 2024 prices",
            "summary_excerpt": "Merlot leads in Pomerol this year.",
            "language": "en", "published_at": "2026-12-15T08:00:00Z",
            "entities": [{"id": "region-bordeaux", "name_zh": "波尔多", "name_en": "Bordeaux"}],
        }]
        done = enrich_items(items, translate_fn=lambda t: "译:" + t[:20])
        self.assertEqual(done, 1)
        self.assertTrue(items[0]["title_zh"].startswith("译:"))
        self.assertIn("据Decanter报道", items[0]["summary_zh"])
        self.assertIn("波尔多", items[0]["summary_zh"])

    def test_enrich_chinese_skips_mt(self):
        from pipelines.translation import enrich_items

        def boom(_t):
            raise AssertionError("MT must not be called for zh items")

        items = [{
            "item_id": "intel-0000000000000001", "source_id": "src-google-news-ningxia",
            "publisher": "华夏酒报", "title": "宁夏出台地理标志办法",
            "summary_excerpt": "宁夏出台办法。", "language": "zh",
            "published_at": "2026-12-15T00:00:00Z", "entities": [],
        }]
        enrich_items(items, translate_fn=boom)
        self.assertEqual(items[0]["title_zh"], "宁夏出台地理标志办法")
        self.assertTrue(items[0]["summary_zh"])


class TestLatestSchemaIfPresent(unittest.TestCase):
    def test_latest_items_schema_valid(self):
        path = ROOT / "data" / "intelligence" / "latest.json"
        if not path.exists():
            self.skipTest("no collected intel yet")
        import jsonschema

        schema = json.loads((ROOT / "schemas" / "intelligence-item.schema.json").read_text(encoding="utf-8"))
        validator = jsonschema.validators.validator_for(schema)(schema)
        data = json.loads(path.read_text(encoding="utf-8"))
        for item in data.get("items", []):
            errors = list(validator.iter_errors(item))
            self.assertEqual(errors, [], f"{item.get('item_id')}: {errors[:2]}")
            self.assertEqual(item["status"], "pending")


if __name__ == "__main__":
    unittest.main()
