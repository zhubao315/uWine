"""R25 Radar quality governance acceptance tests (2026-12-20).

Covers:
- URL / normalised-title / near-title duplicate detection (CJK-safe) and
  keeper selection (curated > discovery, complete summary, earliest capture).
- Publication-date validity (missing / invalid / future / outside 7-day window).
- Chinese summary completeness (two required sections, length, banned labels).
- Live quality report matches stored JSON + Markdown + latest.json.
- Cleanup is surgical (daily archives judged against their own generated_at)
  and idempotent.
- Radar UI renders item.status / item.tier separately, shows source-type +
  authority badges from the registry, and a live quality snapshot strip.
"""

import json
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from pipelines.radar_quality import (  # noqa: E402
    ALLOWED_STATUSES,
    ALLOWED_TIERS,
    MIN_SUMMARY_LEN,
    QUALITY_JSON,
    QUALITY_MD,
    build_quality_report,
    clean_intelligence,
    date_status,
    dedupe_items,
    find_duplicate_groups,
    load_registry,
    normalize_title,
    parse_iso,
    render_quality_markdown,
    summary_flags,
    title_similarity,
)

INTEL_DIR = ROOT / "data" / "intelligence"
SITE_SRC = ROOT / "apps" / "site" / "src"


def _item(item_id, *, title="Example title", publisher="Example", source_id="src-decanter",
          url=None, published_at="2026-12-17T08:00:00Z", captured_at="2026-12-17T09:00:00Z",
          summary_zh="", summary_excerpt="", status="pending", tier="S1", title_zh="例"):
    return {
        "item_id": item_id,
        "source_id": source_id,
        "publisher": publisher,
        "title": title,
        "title_zh": title_zh,
        "summary_zh": summary_zh,
        "summary_excerpt": summary_excerpt,
        "url": url or f"https://example.com/{item_id}",
        "published_at": published_at,
        "captured_at": captured_at,
        "status": status,
        "tier": tier,
    }


GOOD_SUMMARY = (
    "【内容摘要】宁夏贺兰山东麓产区发布新的地理标志管理办法，明确酒庄注册、年份标注与产地范围要求，"
    "相关细则自发布之日起施行，具体条款以原文为准。"
    "【uWine 专业分析】该动态属于产区治理信息，建议酒庄与进口商核对自身产品标签是否符合新规，"
    "并关注后续配套文件。"
)


class TestTitleDedupe(unittest.TestCase):
    def test_url_duplicates_detected_and_keeper_is_richer(self):
        a = _item("intel-a", url="https://example.com/story?utm=x", summary_zh="short")
        b = _item("intel-b", url="https://example.com/story?utm=x", summary_zh=GOOD_SUMMARY)
        kept, groups = dedupe_items([a, b])
        self.assertEqual(len(groups), 1)
        self.assertEqual(groups[0]["reason"], "url")
        # Same source type -> the more complete record wins.
        self.assertEqual(groups[0]["keeper_id"], "intel-b")
        self.assertEqual(groups[0]["removed_ids"], ["intel-a"])
        self.assertEqual([it["item_id"] for it in kept], ["intel-b"])

    def test_exact_title_with_publisher_suffix(self):
        a = _item("intel-1", title="Ningxia wine exports grow - Sohu", publisher="Sohu",
                  source_id="src-google-news-ningxia", captured_at="2026-12-17T06:55:40Z")
        b = _item("intel-2", title="Ningxia wine exports grow", publisher="Sohu",
                  source_id="src-google-news-ningxia", captured_at="2026-12-18T06:02:00Z")
        self.assertEqual(normalize_title(a["title"], a["publisher"], allow_generic_suffix=True),
                         normalize_title(b["title"], b["publisher"], allow_generic_suffix=True))
        kept, groups = dedupe_items([a, b])
        self.assertEqual(groups[0]["reason"], "title")
        # Same source type + no summaries -> earliest captured_at wins.
        self.assertEqual(groups[0]["keeper_id"], "intel-1")
        self.assertEqual([it["item_id"] for it in kept], ["intel-1"])

    def test_google_news_generic_publisher_suffix_fallback(self):
        a = _item("intel-g1", title="宁夏首个水上全景餐酒船引游人 - Sohu", publisher="Sohu",
                  source_id="src-google-news-ningxia")
        b = _item("intel-g2", title="宁夏首个水上全景餐酒船引游人", publisher="sohu.com",
                  source_id="src-google-news-ningxia")
        groups = find_duplicate_groups([a, b])
        self.assertEqual(len(groups), 1)
        self.assertEqual(groups[0]["reason"], "title")

    def test_chinese_near_duplicate_detected(self):
        a = _item("intel-c1", title="宁夏首个水上全景餐酒船引游人", publisher="华夏酒报",
                  source_id="src-google-news-ningxia")
        b = _item("intel-c2", title="宁夏首个水上全景餐酒船吸引游人", publisher="中国日报网",
                  source_id="src-google-news-china-wine")
        self.assertGreaterEqual(title_similarity(a, b), 0.72)
        groups = find_duplicate_groups([a, b])
        self.assertEqual(len(groups), 1)
        self.assertEqual(groups[0]["reason"], "near_title")
        self.assertEqual(groups[0]["similarity"], 0.8)

    def test_curated_source_beats_earlier_discovery(self):
        curated = _item("intel-curated", title="Ningxia wine exports grow", publisher="Decanter",
                        source_id="src-decanter", captured_at="2026-12-18T09:00:00Z")
        discovery = _item("intel-discovery", title="Ningxia wine exports grow - Sohu", publisher="Sohu",
                          source_id="src-google-news-ningxia", captured_at="2026-12-17T06:00:00Z")
        groups = find_duplicate_groups([discovery, curated])
        self.assertEqual(len(groups), 1)
        self.assertEqual(groups[0]["keeper_id"], "intel-curated")
        self.assertEqual(groups[0]["removed_ids"], ["intel-discovery"])

    def test_distinct_articles_not_merged(self):
        # Curated feed titles sharing a series prefix but different subjects must
        # NOT be merged (generic " - subtitle" stripping only applies to discovery).
        a = _item("intel-s1", title="Wines for the 2026 festivities - whites, pinks and oranges",
                  publisher="Jancis Robinson", source_id="src-jancis-robinson")
        b = _item("intel-s2", title="Wines for the 2026 festivities – sweet and/or strong",
                  publisher="Jancis Robinson", source_id="src-jancis-robinson")
        self.assertLess(title_similarity(a, b), 0.72)
        self.assertEqual(find_duplicate_groups([a, b]), [])
        c = _item("intel-s3", title="Bordeaux 2026 en primeur scores")
        d = _item("intel-s4", title="Napa Valley harvest 2026 report")
        self.assertEqual(find_duplicate_groups([c, d]), [])

    def test_dedupe_keeps_unrelated_items_in_original_order(self):
        rows = [
            _item("intel-k1", title="Bordeaux 2026 en primeur scores"),
            _item("intel-k2", title="Napa Valley harvest 2026 report"),
            _item("intel-k3", title="Bordeaux 2026 en primeur scores - Decanter"),
        ]
        kept, groups = dedupe_items(rows)
        self.assertEqual([it["item_id"] for it in kept], ["intel-k1", "intel-k2"])
        self.assertEqual(groups[0]["keeper_id"], "intel-k1")


class TestDateValidity(unittest.TestCase):
    REF = datetime(2026, 12, 20, 5, 47, 57, tzinfo=timezone.utc)

    def test_valid_window_boundaries(self):
        self.assertEqual(date_status({"published_at": "2026-12-20T05:00:00Z"}, self.REF), "valid")
        self.assertEqual(date_status({"published_at": "2026-12-13T00:00:00Z"}, self.REF), "valid")
        # Within the 2-hour clock tolerance.
        self.assertEqual(date_status({"published_at": "2026-12-20T07:00:00Z"}, self.REF), "valid")

    def test_outside_window(self):
        self.assertEqual(date_status({"published_at": "2026-12-12T23:59:59Z"}, self.REF), "outside_window")
        self.assertEqual(date_status({"published_at": "2021-09-15T23:07:12Z"}, self.REF), "outside_window")

    def test_future_missing_invalid(self):
        self.assertEqual(date_status({"published_at": "2026-12-20T09:00:00Z"}, self.REF), "future")
        self.assertEqual(date_status({"published_at": None}, self.REF), "missing")
        self.assertEqual(date_status({}, self.REF), "missing")
        self.assertEqual(date_status({"published_at": "not-a-date"}, self.REF), "invalid")
        self.assertEqual(date_status({"published_at": ""}, self.REF), "missing")


class TestSummaryQuality(unittest.TestCase):
    def test_good_summary_passes(self):
        self.assertGreaterEqual(len(GOOD_SUMMARY), MIN_SUMMARY_LEN)
        self.assertEqual(summary_flags({"summary_zh": GOOD_SUMMARY, "title_zh": "中文标题"}), [])

    def test_missing_and_missing_title(self):
        self.assertEqual(summary_flags({}), ["missing", "missing_title_zh"])

    def test_missing_section_short_and_forbidden(self):
        short = "【内容摘要】太短，且缺少分析部分。"
        flags = summary_flags({"summary_zh": short, "title_zh": "标题"})
        self.assertIn("missing_section:【uWine 专业分析】", flags)
        self.assertIn("too_short", flags)
        banned = GOOD_SUMMARY + "详情请以原文为准。"
        self.assertIn("forbidden_label", summary_flags({"summary_zh": banned, "title_zh": "标题"}))


class TestLiveQualityReport(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.latest = json.loads((INTEL_DIR / "latest.json").read_text(encoding="utf-8"))
        cls.items = cls.latest.get("items", [])
        cls.stored = json.loads(QUALITY_JSON.read_text(encoding="utf-8"))
        cls.registry = load_registry()

    def test_latest_items_have_valid_status_tier_source(self):
        self.assertGreater(len(self.items), 0)
        seen = set()
        for it in self.items:
            self.assertNotIn(it["item_id"], seen, f"duplicate id in latest: {it['item_id']}")
            seen.add(it["item_id"])
            self.assertIn(it["status"], ALLOWED_STATUSES, it["item_id"])
            self.assertIn(it["tier"], ALLOWED_TIERS, it["item_id"])
            meta = self.registry.get(it["source_id"])
            self.assertIsNotNone(meta, f"unregistered source {it['source_id']}")
            self.assertTrue(meta["type"], f"source {it['source_id']} missing type")
            self.assertTrue(meta["type_label"], f"source {it['source_id']} missing type label")

    def test_no_visible_duplicates_or_invalid_dates(self):
        report = build_quality_report(
            self.items,
            latest_generated_at=self.latest.get("generated_at"),
            window_days=int(self.latest.get("window_days") or 7),
            cleanup=self.stored.get("cleanup"),
        )
        self.assertTrue(report["passed"], report["checks"])
        self.assertEqual(report["duplicates"]["group_count"], 0)
        self.assertEqual(report["dates"]["valid"], len(self.items))
        for key in ("missing", "invalid", "future", "outside_window"):
            self.assertEqual(report["dates"][key], 0, key)
        self.assertEqual(report["summaries"]["complete"], len(self.items))
        self.assertEqual(report["summaries"]["incomplete"], 0)

    def test_stored_report_and_markdown_match_recompute(self):
        self.assertTrue(self.stored["passed"])
        computed = build_quality_report(
            self.items,
            latest_generated_at=self.latest.get("generated_at"),
            window_days=int(self.latest.get("window_days") or 7),
            cleanup=self.stored.get("cleanup"),
            report_generated_at=parse_iso(self.stored["generated_at"]),
        )
        self.assertEqual(computed, self.stored)
        self.assertEqual(render_quality_markdown(computed), QUALITY_MD.read_text(encoding="utf-8"))
        self.assertIn("URL / 标题去重", QUALITY_MD.read_text(encoding="utf-8"))

    def test_cleanup_record_is_explicit(self):
        cleanup = self.stored.get("cleanup")
        self.assertIsInstance(cleanup, dict)
        self.assertGreaterEqual(cleanup.get("removed_stale", 0), 1)
        self.assertGreaterEqual(cleanup.get("removed_duplicates", 0), 1)
        self.assertEqual(cleanup.get("duplicate_removed_ids"), ["intel-2140e43b1f515dc4"])
        # The removed duplicate must no longer exist in any stored archive.
        for path in list((INTEL_DIR / "daily").glob("*.json")) + [INTEL_DIR / "latest.json"]:
            self.assertNotIn("intel-2140e43b1f515dc4", path.read_text(encoding="utf-8"), path.name)


class TestCleanIntelligenceTemp(unittest.TestCase):
    def test_cleanup_is_surgical_and_idempotent(self):
        with tempfile.TemporaryDirectory() as tmp:
            intel_dir = Path(tmp) / "intelligence"
            daily_dir = intel_dir / "daily"
            daily_dir.mkdir(parents=True)

            def write(path, data):
                path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

            daily_items = [
                _item("intel-dup-a", title="Repeat story", source_id="src-decanter",
                      published_at="2026-12-17T00:00:00Z", captured_at="2026-12-17T08:00:00Z"),
                _item("intel-dup-b", title="Repeat story - Sohu", publisher="Sohu",
                      source_id="src-google-news-ningxia", published_at="2026-12-17T00:00:00Z",
                      captured_at="2026-12-17T09:00:00Z"),
                _item("intel-stale", title="Old story", published_at="2026-12-01T00:00:00Z"),
                _item("intel-invalid", title="Bad date", published_at="bad-date"),
                _item("intel-future", title="Future story", published_at="2026-12-19T00:00:00Z"),
            ]
            write(daily_dir / "2026-12-18.json", {
                "date": "2026-12-18", "generated_at": "2026-12-18T06:00:00Z",
                "sources": [], "items": daily_items,
            })
            latest_items = [
                _item("intel-dup-a", title="Repeat story", source_id="src-decanter",
                      published_at="2026-12-17T00:00:00Z", captured_at="2026-12-17T08:00:00Z"),
                _item("intel-dup-b", title="Repeat story - Sohu", publisher="Sohu",
                      source_id="src-google-news-ningxia", published_at="2026-12-17T00:00:00Z",
                      captured_at="2026-12-17T09:00:00Z"),
                _item("intel-keep", title="Fresh story", published_at="2026-12-19T00:00:00Z"),
                _item("intel-old-latest", title="Dropped from latest", published_at="2026-12-12T00:00:00Z"),
            ]
            (intel_dir / "latest.json").write_text(json.dumps({
                "generated_at": "2026-12-20T06:00:00Z", "window_days": 7,
                "sources": [], "items": latest_items,
            }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

            now = datetime(2026, 12, 20, 10, 0, 0, tzinfo=timezone.utc)
            result = clean_intelligence(intel_dir=intel_dir, window_days=7, now=now)

            self.assertEqual(result["removed_duplicates"], 1)
            self.assertEqual(result["duplicate_removed_ids"], ["intel-dup-b"])
            self.assertEqual(result["removed_stale"], 2)  # daily stale + latest old
            self.assertEqual(result["removed_invalid_date"], 2)  # invalid + future
            self.assertIn("latest.json", result["files_touched"])
            self.assertIn("daily/2026-12-18.json", result["files_touched"])

            daily_after = json.loads((daily_dir / "2026-12-18.json").read_text(encoding="utf-8"))
            self.assertEqual([it["item_id"] for it in daily_after["items"]], ["intel-dup-a"])
            latest_after = json.loads((intel_dir / "latest.json").read_text(encoding="utf-8"))
            self.assertEqual({it["item_id"] for it in latest_after["items"]}, {"intel-dup-a", "intel-keep"})

            # Idempotent second pass removes nothing.
            again = clean_intelligence(intel_dir=intel_dir, window_days=7, now=now)
            self.assertEqual(again["removed_duplicates"], 0)
            self.assertEqual(again["removed_stale"], 0)
            self.assertEqual(again["removed_invalid_date"], 0)
            self.assertEqual(again["files_touched"], [])


class TestRadarUiContracts(unittest.TestCase):
    def test_radar_index_uses_item_fields_and_quality_strip(self):
        src = (SITE_SRC / "pages" / "radar" / "index.astro").read_text(encoding="utf-8")
        self.assertNotIn('status="pending"', src)
        self.assertNotIn('tier="S1"', src)
        self.assertIn("status: it.status", src)
        self.assertIn("tier: it.tier", src)
        self.assertIn("source_label: sourceMeta[it.source_id]?.name ?? it.publisher", src)
        explorer = (SITE_SRC / "components" / "RadarExplorer.tsx").read_text(encoding="utf-8")
        self.assertIn("{item.tier}", explorer)
        self.assertIn("权威等级", explorer)
        self.assertIn("getRadarQuality", src)
        self.assertIn("采集质量快照", src)
        self.assertIn("信号等级 S1–S4", src)
        self.assertIn("核验状态", src)
        self.assertIn("来源徽章", src)

    def test_radar_detail_and_history_use_item_fields(self):
        detail = (SITE_SRC / "pages" / "radar" / "news" / "[id].astro").read_text(encoding="utf-8")
        self.assertNotIn('status="pending"', detail)
        self.assertNotIn('tier="S1"', detail)
        self.assertIn("status={item.status} tier={item.tier}", detail)
        self.assertIn("<SourceBadge sourceId={item.source_id} />", detail)
        self.assertIn("radarStatusLabel(item.status)", detail)
        day = (SITE_SRC / "pages" / "radar" / "history" / "[date].astro").read_text(encoding="utf-8")
        self.assertIn("status={it.status} tier={it.tier}", day)
        self.assertIn("<SourceBadge sourceId={it.source_id} />", day)

    def test_status_pill_labels_axes_and_source_badge_reads_registry(self):
        pill = (SITE_SRC / "components" / "StatusPill.astro").read_text(encoding="utf-8")
        self.assertIn("radarStatusLabel", pill)
        self.assertIn("labelled", pill)
        self.assertIn("信号 ${tier}", pill)
        self.assertIn("状态 ${label}", pill)
        badge = (SITE_SRC / "components" / "SourceBadge.astro").read_text(encoding="utf-8")
        self.assertIn("getIntelSourceMeta", badge)
        self.assertIn("type_label", badge)
        self.assertIn("authority_level", badge)
        data = (SITE_SRC / "lib" / "data.ts").read_text(encoding="utf-8")
        for key in ("official_body", "award_organizer", "appellation_authority",
                    "professional_media", "commercial_service", "social"):
            self.assertIn(f"{key}:", data)
        self.assertIn("getRadarQuality", data)
        self.assertIn("current.type = value", data)
        self.assertIn("current.authority_level = value", data)


class TestPipelineHooks(unittest.TestCase):
    def test_collect_applies_date_gate_and_dedupe_and_writes_quality(self):
        intel = (ROOT / "pipelines" / "intelligence.py").read_text(encoding="utf-8")
        self.assertIn("from .radar_quality import", intel)
        self.assertIn("date_status({\"published_at\": item.get(\"published_at\")}, captured_dt", intel)
        self.assertIn("new_items, dedup_groups = dedupe_items(new_items)", intel)
        self.assertIn("rolling, rolling_groups = dedupe_items(rolling)", intel)
        self.assertIn("write_quality_report(quality)", intel)
        self.assertIn("deduped_rolling", intel)

    def test_cli_exposes_radar_quality(self):
        cli = (ROOT / "pipelines" / "cli.py").read_text(encoding="utf-8")
        self.assertIn('sub.add_parser("radar-quality"', cli)
        self.assertIn("def cmd_radar_quality", cli)
        self.assertIn('args.command == "radar-quality"', cli)


if __name__ == "__main__":
    unittest.main()
