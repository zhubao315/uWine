"""Round-02 content standard fixtures (docs/data-governance/content-standard.md).

Locks: content.schema conditional requirements, the A-E grade cap table,
the relations registry coverage of current data, and the verification
rollup migration list. When M1 (rollup migration) is executed, update
EXPECTED_ROLLUP_MISMATCH to the empty set in the same commit.
"""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# --- grade cap table: direct encoding of content-standard.md section 3 ---
GRADE_ORDER = ["A", "B", "C", "D", "E"]


def grade_cap(item, *, allowed_use_ok=True):
    if item["source_type"] == "synthetic":
        return "E"
    if item["license_status"] == "unknown":
        return "D"
    if item["license_status"] == "pending":
        return "C"
    if item["license_status"] == "restricted" and not allowed_use_ok:
        return "D"
    if item.get("claim_type") == "sponsored":
        return "B"
    if item["content_type"] == "opinion":
        cap = "B"
    elif item["source_type"] == "official":
        cap = "A"
    elif item["source_type"] in ("professional_media", "expert_contribution"):
        cap = "B"
    elif item["source_type"] == "community":
        cap = "C"
    else:
        cap = "B"
    if item["content_type"] == "research" and item["source_type"] != "official":
        cap = min(cap, "B", key=GRADE_ORDER.index) if GRADE_ORDER.index(cap) < GRADE_ORDER.index("B") else cap
    if not item.get("sources") and item["content_type"] != "guide":
        cap = "D" if GRADE_ORDER.index("D") > GRADE_ORDER.index(cap) else cap
    return cap


def base_item(**over):
    item = {
        "id": "content-test-001",
        "slug": "test-item",
        "content_type": "guide",
        "title": "示例内容",
        "language": "zh-CN",
        "category": "入门",
        "summary": "示例摘要。",
        "published_at": "2026-12-15T00:00:00Z",
        "updated_at": "2026-12-15T00:00:00Z",
        "author": "uWine 编辑部",
        "source_type": "professional_media",
        "quality_grade": "B",
        "license_status": "open",
        "verification_notes": "示意：少量不确定性已标注。",
    }
    item.update(over)
    return item


def validate(item):
    import jsonschema

    schema = json.loads((ROOT / "schemas/content.schema.json").read_text(encoding="utf-8"))
    return list(jsonschema.Draft202012Validator(schema).iter_errors(item))


class TestContentSchema(unittest.TestCase):
    def test_all_seven_types_have_valid_fixture(self):
        fixtures = [
            base_item(),
            base_item(id="content-test-news", slug="news-1", content_type="news",
                      event_time="2026-12-10",
                      sources=[{"source_id": "src-oiv", "url": "https://www.oiv.int/example"}]),
            base_item(id="content-test-research", slug="research-1", content_type="research",
                      publisher="示例研究机构", citations=["https://example.org/report"]),
            base_item(id="content-test-analysis", slug="analysis-1", content_type="analysis",
                      claim_type="ai_analysis"),
            base_item(id="content-test-opinion", slug="opinion-1", content_type="opinion",
                      claim_type="author_opinion", quality_grade="B"),
            base_item(id="content-test-tasting", slug="tasting-1", content_type="tasting-record",
                      taster="示例品鉴者", tasted_at="2026-12-01",
                      related_wines=["wine-example-001"]),
            base_item(id="content-test-pairing", slug="pairing-1", content_type="pairing-guide",
                      dish="麻婆豆腐"),
        ]
        for item in fixtures:
            errors = validate(item)
            self.assertEqual(errors, [], f"{item['content_type']}: {[e.message for e in errors]}")

    def test_news_without_event_time_or_url_rejected(self):
        no_event = base_item(content_type="news", sources=[{"source_id": "src-oiv", "url": "https://www.oiv.int/x"}])
        self.assertTrue(validate(no_event))
        no_url = base_item(content_type="news", event_time="2026-12-10", sources=[{"source_id": "src-oiv"}])
        self.assertTrue(validate(no_url))
        empty_sources = base_item(content_type="news", event_time="2026-12-10", sources=[])
        self.assertTrue(validate(empty_sources))

    def test_sponsored_without_disclosure_rejected(self):
        item = base_item(content_type="analysis", claim_type="sponsored", commercial_disclosure=None)
        self.assertTrue(validate(item))
        item["commercial_disclosure"] = "本内容含商业合作，已披露。"
        self.assertEqual(validate(item), [])

    def test_research_without_publisher_rejected(self):
        item = base_item(content_type="research", citations=["https://example.org/r"])
        self.assertTrue(validate(item))


class TestGradeCap(unittest.TestCase):
    def test_cap_table(self):
        cases = [
            (base_item(source_type="synthetic", quality_grade="A"), "E"),
            (base_item(source_type="official", content_type="news", quality_grade="A",
                       event_time="2026-12-10",
                       sources=[{"source_id": "src-oiv", "url": "https://www.oiv.int/x"}]), "A"),
            (base_item(source_type="professional_media", quality_grade="A"), "B"),
            (base_item(source_type="community", quality_grade="B"), "C"),
            (base_item(license_status="unknown", quality_grade="A"), "D"),
            (base_item(license_status="pending", quality_grade="B"), "C"),
            (base_item(content_type="analysis", claim_type="sponsored",
                       commercial_disclosure="已披露", quality_grade="A"), "B"),
            (base_item(content_type="news", event_time="2026-12-10", quality_grade="B"), "D"),
        ]
        for item, expected_cap in cases:
            self.assertEqual(grade_cap(item), expected_cap, item["id"])


def load_entities():
    regions = json.loads((ROOT / "data/seed/regions.json").read_text(encoding="utf-8"))["entities"]
    wineries = json.loads((ROOT / "data/seed/wineries.json").read_text(encoding="utf-8"))["entities"]
    return regions + wineries


class TestRelationsRegistry(unittest.TestCase):
    def test_registry_covers_current_data(self):
        registry = json.loads((ROOT / "schemas/relations.registry.json").read_text(encoding="utf-8"))
        allowed = {"parent_ids": set(), "related_ids": set()}
        known_types = {"country", "region", "appellation", "vineyard", "winery", "producer",
                       "person", "wine", "vintage", "grape", "bottle"}
        for rel in registry["relations"]:
            for t in rel["from_types"] + rel["to_types"]:
                if rel["storage"] in allowed:  # cross-layer rows use content/signal type names
                    self.assertIn(t, known_types, rel["name"])
            if rel["storage"] in allowed:
                for f in rel["from_types"]:
                    for t in rel["to_types"]:
                        allowed[rel["storage"]].add((f, t))
        entities = load_entities()
        by_id = {e["id"]: e for e in entities}
        for e in entities:
            for storage in ("parent_ids", "related_ids"):
                for ref in e.get(storage, []):
                    self.assertIn(ref, by_id, f"{e['id']} {storage} -> missing {ref}")
                    pair = (e["entity_type"], by_id[ref]["entity_type"])
                    self.assertIn(pair, allowed[storage], f"{e['id']} pair {pair} not in registry ({storage})")
            self.assertFalse(set(e.get("parent_ids", [])) & set(e.get("related_ids", [])),
                             f"{e['id']} duplicates a relation across parent/related")


class TestVerificationRollup(unittest.TestCase):
    # Migration M1 list (content-standard.md §4). Originally 3 entities
    # (measured 2026-12-15 round-02); a concurrent Atlas verification session
    # promoted 4 more profiles to verified later the same day while their
    # coordinates stayed unverified, expanding the list to 7. Re-measure at M1.
    EXPECTED_ROLLUP_MISMATCH = {
        "appellation-chianti-classico", "appellation-barolo", "region-shandong-jiaodong",
        "region-elqui", "appellation-medoc", "region-yunnan-shangrila", "appellation-rioja-alavesa",
    }

    @staticmethod
    def rollup(entity):
        ver = (entity.get("attributes") or {}).get("verification") or {}
        profile = (ver.get("profile") or {}).get("status")
        coords = (ver.get("coordinates") or {}).get("status")
        if profile in ("disputed", "retracted") or coords in ("disputed", "retracted"):
            return "disputed" if "disputed" in (profile, coords) else "retracted"
        if entity.get("entity_type") == "country":
            return "pending"
        geo_types = {"country", "region", "appellation", "vineyard", "winery", "producer"}
        if entity.get("entity_type") in geo_types:
            return "verified" if profile == "verified" and coords == "verified" else "pending"
        return "verified" if profile == "verified" else "pending"

    def test_rollup_mismatch_matches_migration_list(self):
        entities = load_entities()
        mismatch = {e["id"] for e in entities if self.rollup(e) != e.get("verification_status")}
        self.assertEqual(mismatch, self.EXPECTED_ROLLUP_MISMATCH)


if __name__ == "__main__":
    unittest.main()
