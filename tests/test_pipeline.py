import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from pipelines.normalizers.normalize import normalize_record  # noqa: E402
from pipelines.signals.rules import build_candidates, comparable_price_groups, price_anomaly_candidates  # noqa: E402
from pipelines.verification.checker import cap_tier, find_forbidden, verify_record  # noqa: E402


SOURCES = {
    "src-synthetic-sample": {"source_id": "src-synthetic-sample", "authority_level": "C"},
    "src-oiv": {"source_id": "src-oiv", "authority_level": "A"},
}


class TestNormalize(unittest.TestCase):
    def test_text_and_ids(self):
        rec = normalize_record({"title": "  示例   标题 ", "source_id": "OIV", "published_at": "2026-12-15T08:00:00+08:00"})
        self.assertEqual(rec["title"], "示例 标题")
        self.assertEqual(rec["source_id"], "src-oiv")
        self.assertTrue(rec["published_at"].endswith("Z"))

    def test_date_only_kept(self):
        rec = normalize_record({"event_time": "2026-12-10"})
        self.assertEqual(rec["event_time"], "2026-12-10")


class TestVerification(unittest.TestCase):
    def test_synthetic_capped_s1_pending(self):
        rec = {"id": "x-example", "source_id": "src-synthetic-sample", "verification_status": "verified", "fact": "示例"}
        v = verify_record(rec, sources=SOURCES)
        self.assertEqual(v.status, "pending")
        self.assertEqual(v.max_tier, "S1")

    def test_unknown_source_pending(self):
        v = verify_record({"source_id": "src-nope", "fact": "x"}, sources=SOURCES)
        self.assertEqual(v.status, "pending")

    def test_forbidden_phrase_disputed(self):
        rec = {"source_id": "src-oiv", "verification_status": "verified", "fact": "值得囤"}
        v = verify_record(rec, sources=SOURCES)
        self.assertEqual(v.status, "disputed")

    def test_cap_tier(self):
        self.assertEqual(cap_tier("S4", "S1"), "S1")
        self.assertEqual(cap_tier("S1", "S4"), "S1")

    def test_find_forbidden(self):
        self.assertTrue(find_forbidden("这是天花板级别"))
        self.assertFalse(find_forbidden("这是正常的品鉴记录"))


class TestCandidates(unittest.TestCase):
    def test_build_candidates_synthetic_is_sample(self):
        recs = [{
            "kind": "award_event", "title": "示例获奖", "fact": "示例事实",
            "source_id": "src-synthetic-sample", "verification_status": "pending",
            "event_time": "2026-12-10", "published_at": "2026-12-15T08:00:00Z",
        }]
        out = build_candidates(recs, sources=SOURCES)
        self.assertEqual(len(out), 1)
        self.assertEqual(out[0]["tier"], "S1")
        self.assertEqual(out[0]["status"], "pending")
        self.assertTrue(out[0]["sample"])
        for role in ("enthusiast", "merchant", "winery"):
            self.assertIn(role, out[0]["audiences"])


class TestPriceGate(unittest.TestCase):
    BASE = {
        "wine_id": "wine-example", "vintage_id": "vintage-example", "market": "CN",
        "currency": "CNY", "bottle_size_ml": 750, "tax_included": True,
        "shipping_included": False, "offer_type": "retail",
        "source_id": "src-oiv", "availability": "in_stock",
    }

    def test_unverified_never_anomaly(self):
        obs = [
            {**self.BASE, "merchant_id": "m1", "price": 100, "observed_at": "2026-12-15T00:00:00Z", "verification_status": "pending"},
            {**self.BASE, "merchant_id": "m2", "price": 200, "observed_at": "2026-12-15T00:00:00Z", "verification_status": "pending"},
        ]
        self.assertEqual(price_anomaly_candidates(obs), [])

    def test_verified_spread_is_s3_only(self):
        obs = [
            {**self.BASE, "merchant_id": "m1", "price": 100, "observed_at": "2026-12-15T00:00:00Z", "verification_status": "verified"},
            {**self.BASE, "merchant_id": "m2", "price": 150, "observed_at": "2026-12-15T01:00:00Z", "verification_status": "verified"},
        ]
        out = price_anomaly_candidates(obs)
        self.assertEqual(len(out), 1)
        self.assertEqual(out[0]["tier"], "S3")
        self.assertEqual(out[0]["status"], "pending")

    def test_incomparable_excluded(self):
        obs = [
            {**self.BASE, "merchant_id": "m1", "price": 100, "bottle_size_ml": 750, "observed_at": "2026-12-15T00:00:00Z", "verification_status": "verified"},
            {**self.BASE, "merchant_id": "m2", "price": 200, "bottle_size_ml": 1500, "observed_at": "2026-12-15T00:00:00Z", "verification_status": "verified"},
        ]
        self.assertEqual(comparable_price_groups(obs), {})


if __name__ == "__main__":
    unittest.main()
