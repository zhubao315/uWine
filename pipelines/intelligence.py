"""Daily intelligence collection orchestration.

Pipeline: configured RSS sources -> parse -> relevance/governance filter
-> entity tagging (regions/grapes/countries) -> dedupe (content hash +
canonical URL + seen-state) -> daily archive + rolling latest window +
Markdown report. All items are status=pending (discovery layer): they are
leads with source links, NOT verified facts. Promotion to signals still
goes through verification + human review (see pipelines/verification).
"""
from __future__ import annotations

import hashlib
import json
import re
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from .collectors.rss import canonical_url, fetch_url, parse_feed
from .event_time import extract_event_time
from .radar_quality import (
    FRESHNESS_WINDOW_DAYS,
    build_quality_report,
    date_status,
    dedupe_items,
    parse_iso,
    read_cleanup_log,
    write_quality_report,
)
from .verification.checker import find_forbidden

ROOT = Path(__file__).resolve().parents[1]
INTEL_DIR = ROOT / "data" / "intelligence"

# Throughput budget (2026-12-24 scale-up): ~45 configured feeds × up to 60
# per-source candidates, 8 collection runs/day, 7-day rolling window.
# Hard caps keep GitHub Pages build and quality gates bounded.
_PER_SOURCE_CAP = 60
_DAILY_CAP = 600
_LATEST_CAP = 2000
_SEEN_CAP = 50000
_FETCH_WORKERS = 12
_FRESHNESS_WINDOW_DAYS = FRESHNESS_WINDOW_DAYS


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _now_iso() -> str:
    return _now().strftime("%Y-%m-%dT%H:%M:%SZ")


def load_alias_index() -> list[dict[str, Any]]:
    """Entity alias list from seed data for tagging headlines."""
    aliases: list[dict[str, Any]] = []
    seed_dir = ROOT / "data" / "seed"
    for path in sorted(seed_dir.glob("*.json")):
        if path.name in ("wineries.json", "images.json"):
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        for ent in data.get("entities", []):
            if ent.get("entity_type") == "country":
                names = [ent["name"].get("zh"), ent["name"].get("en")]
            else:
                # Entity names/aliases only. Grape names are deliberately NOT
                # aliases: matching "Cabernet Sauvignon" would tag every
                # Cabernet region and drown the actual place names.
                names = [ent["name"].get("zh"), ent["name"].get("en"), *(ent["name"].get("aliases") or [])]
            for name in names:
                if name and len(name.strip()) >= 2:
                    aliases.append({"id": ent["id"], "name_zh": ent["name"].get("zh", ""), "name_en": ent["name"].get("en", ""), "alias": name.strip()})
    # extra high-value alias not in seed names
    aliases.append({"id": "region-ningxia-helan", "name_zh": "贺兰山东麓（宁夏）", "name_en": "Helan Mountain East Foothills (Ningxia)", "alias": "宁夏"})
    # English demonym/adjective forms for countries. Headlines routinely say
    # "Greek wine" rather than "Greece wine"; without these the noun-only alias
    # missed them, which was a major contributor to the 48% no-entity rate.
    # Only unambiguous demonyms are listed; ambiguous or identical forms
    # (e.g. "New Zealand") are skipped.
    _COUNTRY_ADJECTIVES = {
        "country-greece": ["Greek"],
        "country-italy": ["Italian"],
        "country-france": ["French"],
        "country-spain": ["Spanish"],
        "country-portugal": ["Portuguese"],
        "country-germany": ["German"],
        "country-austria": ["Austrian"],
        "country-hungary": ["Hungarian"],
        "country-croatia": ["Croatian"],
        "country-romania": ["Romanian"],
        "country-bulgaria": ["Bulgarian"],
        "country-canada": ["Canadian"],
        "country-chile": ["Chilean"],
        "country-argentina": ["Argentine", "Argentinian"],
        "country-southafrica": ["South African"],
        "country-australia": ["Australian"],
        "country-japan": ["Japanese"],
        "country-georgia": ["Georgian"],
        "country-china": ["Chinese"],
        "country-us": ["American"],
        "country-uk": ["British"],
        "country-brazil": ["Brazilian"],
        "country-uruguay": ["Uruguayan"],
        "country-lebanon": ["Lebanese"],
        "country-slovenia": ["Slovenian"],
    }
    country_by_id = {a["id"]: a for a in aliases if a["id"].startswith("country-")}
    for cid, adjectives in _COUNTRY_ADJECTIVES.items():
        base = country_by_id.get(cid)
        if not base:
            continue
        for adj in adjectives:
            aliases.append({
                "id": cid,
                "name_zh": base["name_zh"],
                "name_en": base["name_en"],
                "alias": adj,
            })
    # Curated short forms for regions whose full name is too long to appear
    # verbatim in headlines ("Rhône 2025 vintage" vs alias "Rhône Valley").
    # Only added where the short form is unambiguous in a wine context —
    # generic words like "Valley" or "Mosel" alone would over-match.
    _REGION_SHORT_FORMS = {
        "region-rhone": ["Rhône", "Rhone"],
        "region-napa-valley": ["Napa"],
        "region-douro": ["Douro"],
        "region-loire": ["Loire"],
        "region-barossa": ["Barossa"],
        "region-sonoma": ["Sonoma"],
        "region-tuscany": ["Toscana", "Chianti"],
        "region-piedmont": ["Piemonte", "Barolo", "Barbaresco"],
        "region-rioja": ["Rioja"],
        "region-mosel": ["Moselle"],
        "region-marlborough": ["Marlborough"],
        "region-mendoza": ["Mendoza"],
        "region-stellenbosch": ["Stellenbosch"],
        "region-champagne": ["Champagne"],
        "region-burgundy": ["Bourgogne"],
        "region-bordeaux": ["Bordelais"],
        "region-california": ["Californian"],
        "country-us": ["US", "USA", "U.S.", "U.S.A."],
        "country-uk": ["UK", "Britain", "England", "Scotland", "Wales"],
        "country-newzealand": ["Aotearoa"],
        "country-southafrica": ["RSA"],
        "country-china": ["PRC"],
    }
    region_by_id = {a["id"]: a for a in aliases}
    for rid, forms in _REGION_SHORT_FORMS.items():
        base = region_by_id.get(rid)
        if not base:
            continue
        for form in forms:
            aliases.append({
                "id": rid,
                "name_zh": base["name_zh"],
                "name_en": base["name_en"],
                "alias": form,
            })
    # Dedupe (id, alias) pairs: seed data sometimes lists a winery's English
    # name both as name.en and inside aliases, producing redundant entries.
    # Harmless for correctness (tag_entities keys by id) but wastes scan time.
    seen_pairs: set[tuple[str, str]] = set()
    deduped: list[dict[str, Any]] = []
    for entry in aliases:
        key = (entry["id"], entry["alias"].lower())
        if key in seen_pairs:
            continue
        seen_pairs.add(key)
        deduped.append(entry)
    aliases = deduped
    # longest aliases first so specific names win over substrings
    aliases.sort(key=lambda a: -len(a["alias"]))
    return aliases


def tag_entities(text: str, aliases: list[dict[str, Any]], *, limit: int = 6) -> list[dict[str, Any]]:
    low = text.lower()
    found: dict[str, dict[str, Any]] = {}
    for entry in aliases:
        alias = entry["alias"]
        key = alias.lower()
        # Short Latin aliases ("US", "UK", "Napa") need word boundaries,
        # otherwise "us" matches inside "must"/"business".
        if key.isascii() and len(key) <= 5:
            hit = re.search(r"(?<![a-z0-9])" + re.escape(key) + r"(?![a-z0-9])", low) is not None
        else:
            hit = key in low
        if hit and entry["id"] not in found:
            found[entry["id"]] = {
                "id": entry["id"],
                "name_zh": entry["name_zh"],
                "name_en": entry["name_en"],
                "matched": alias,
            }
            if len(found) >= limit:
                break
    # drop the empty-id pseudo entries from the returned entity list but
    # keep their match signal via topics in caller if needed
    return [v for v in found.values() if v["id"]]


_CHINA_TERMS = ("中国", "宁夏", "新疆", "山东", "河北", "云南", "烟台", "怀来", "张家口", "香格里拉", "贺兰山")
# Shared wine-relevance vocabulary for discovery (search-query) feeds.
# Curated wine feeds are wine-only by construction; query feeds are not.
_WINE_TERMS = (
    "wine", "wines", "winery", "wineries", "vintage", "vineyard", "viticulture",
    "champagne", "bordeaux", "burgundy", "riesling", "malbec", "napa", "grape",
    "vin", "vins", "vignoble", "vino", "bodega", "cantina", "wein", "winzer",
    "vinho", "葡萄酒", "酒庄", "产区", "葡萄园", "葡萄", "酿酒", "贺兰山",
)


def passes_relevance(source_id: str, text: str) -> bool:
    """Discovery sources (Google News) need a stricter relevance gate:
    curated feeds are wine-only by construction, query feeds are not."""
    if source_id == "src-google-news-ningxia":
        return "宁夏" in text or "贺兰山" in text
    if source_id == "src-google-news-china-wine":
        return "葡萄酒" in text and any(t in text for t in _CHINA_TERMS)
    if source_id.startswith("src-gnews-"):
        low = text.lower()
        return any(term in low for term in _WINE_TERMS)
    return True


def content_hash(source_id: str, canonical: str, title: str) -> str:
    norm_title = re.sub(r"\s+", " ", title.lower()).strip()
    payload = f"{source_id}|{canonical}|{norm_title}"
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def load_seen() -> dict[str, Any]:
    path = INTEL_DIR / "seen.json"
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return {"hashes": {}, "updated_at": None}


def save_seen(state: dict[str, Any]) -> None:
    INTEL_DIR.mkdir(parents=True, exist_ok=True)
    hashes: dict = state.get("hashes") or {}
    if len(hashes) > _SEEN_CAP:
        keep = sorted(hashes.items(), key=lambda kv: kv[1])[-_SEEN_CAP:]
        state["hashes"] = dict(keep)
    state["updated_at"] = _now_iso()
    (INTEL_DIR / "seen.json").write_text(
        json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _fetch_feeds(active: list[tuple[str, dict[str, Any]]]) -> dict[str, tuple[bytes | None, str | None]]:
    """Fetch all configured feeds concurrently; one bad host never stalls the batch."""
    results: dict[str, tuple[bytes | None, str | None]] = {}

    def one(source_id: str, src: dict[str, Any]) -> tuple[str, tuple[bytes | None, str | None]]:
        url = src.get("feed_url") or src.get("query_url")
        try:
            return source_id, (fetch_url(url), None)
        except Exception as exc:  # noqa: BLE001 - per-source isolation, reported explicitly
            return source_id, (None, f"{type(exc).__name__}: {exc}")

    with ThreadPoolExecutor(max_workers=_FETCH_WORKERS) as pool:
        futures = [pool.submit(one, sid, src) for sid, src in active]
        for fut in as_completed(futures):
            sid, outcome = fut.result()
            results[sid] = outcome
    return results


def collect(sources: dict[str, Any], *, dry_run: bool = False, today: str | None = None) -> dict[str, Any]:
    """Collect from every source that has feed_url/query_url configured."""
    today = today or _now().date().isoformat()
    captured_at = _now_iso()
    captured_dt = parse_iso(captured_at) or _now()
    aliases = load_alias_index()
    state = load_seen()
    seen_hashes: set[str] = set((state.get("hashes") or {}).keys())

    source_reports: list[dict[str, Any]] = []
    new_items: list[dict[str, Any]] = []
    seen_in_run: set[str] = set()

    active = [
        (sid, src) for sid, src in sorted(sources.items())
        if src.get("feed_url") or src.get("query_url")
    ]
    fetched_by_source = _fetch_feeds(active)

    for source_id, src in active:
        report: dict[str, Any] = {
            "source_id": source_id, "ok": False, "fetched": 0, "kept": 0,
            "error": None, "filtered": 0, "dropped_date": 0,
        }
        raw, error = fetched_by_source.get(source_id, (None, "not fetched"))
        if error or raw is None:
            report["error"] = error or "empty response"
            source_reports.append(report)
            continue
        try:
            parsed = parse_feed(raw, source_id=source_id, publisher_default=src.get("name", ""))
        except Exception as exc:  # noqa: BLE001 - per-source isolation, reported explicitly
            report["error"] = f"{type(exc).__name__}: {exc}"
            source_reports.append(report)
            continue
        report["ok"] = True
        report["fetched"] = len(parsed)
        report["filtered"] = 0
        report["dropped_date"] = 0
        kept_for_source = 0
        for item in parsed:
            if kept_for_source >= _PER_SOURCE_CAP or len(new_items) >= _DAILY_CAP:
                break
            text = f"{item['title']} {item['excerpt']}"
            if not passes_relevance(source_id, text):
                report["filtered"] += 1
                continue
            if find_forbidden(text):
                report["filtered"] += 1
                continue  # governance: marketing-flavoured headlines are dropped, not published
            # Date validity gate: feed archives routinely expose old posts as
            # "new" entries. Reject missing/invalid/future/out-of-window dates
            # instead of presenting stale articles as daily news.
            if date_status({"published_at": item.get("published_at")}, captured_dt,
                           window_days=_FRESHNESS_WINDOW_DAYS) != "valid":
                report["filtered"] += 1
                report["dropped_date"] += 1
                continue
            canonical = canonical_url(item["url"])
            chash = content_hash(source_id, canonical, item["title"])
            if chash in seen_hashes or chash in seen_in_run:
                continue
            seen_in_run.add(chash)
            entities = tag_entities(text, aliases)
            # Round 5: separate event occurrence time from publication/capture time.
            # Stays null when the text carries no temporal signal — never inferred
            # from captured_at, which is what caused old articles to read as new events.
            event_dt, event_conf = (None, None)
            try:
                pub_dt = datetime.fromisoformat(item["published_at"].replace("Z", "+00:00"))
                event_dt, event_conf = extract_event_time(text, pub_dt.replace(tzinfo=None))
            except (ValueError, AttributeError, TypeError):
                pass
            new_items.append({
                "item_id": f"intel-{chash[:16]}",
                "content_hash": chash,
                "source_id": source_id,
                "publisher": item["publisher"] or src.get("name", ""),
                "title": item["title"],
                "summary_excerpt": item["excerpt"],
                "url": item["url"],
                "canonical_url": canonical,
                "event_at": event_dt.isoformat() + "Z" if event_dt else None,
                "event_at_confidence": event_conf,
                "published_at": item["published_at"],
                "captured_at": captured_at,
                "language": "zh" if re.search(r"[\u4e00-\u9fff]", item["title"]) else "en",
                "entities": entities,
                "status": "pending",
                "tier": "S1",
                "sample": False,
            })
            kept_for_source += 1
        report["kept"] = kept_for_source
        source_reports.append(report)

    # Cross-source dedupe within this run (canonical URL / normalised title /
    # near-identical title); curated sources win over discovery feeds.
    new_items, dedup_groups = dedupe_items(new_items)
    deduped_in_run = sum(len(g["removed_ids"]) for g in dedup_groups)
    kept_by_source = {}
    for it in new_items:
        kept_by_source[it["source_id"]] = kept_by_source.get(it["source_id"], 0) + 1
    for rep in source_reports:
        rep["kept"] = kept_by_source.get(rep["source_id"], 0)
    new_items.sort(key=lambda i: (i["published_at"] or ""), reverse=True)
    summary = {
        "generated_at": captured_at,
        "date": today,
        "new_items": len(new_items),
        "deduped_in_run": deduped_in_run,
        "sources": source_reports,
    }
    if dry_run:
        return {**summary, "items": new_items, "dry_run": True}

    # Chinese translation + summaries for new items (best-effort MT).
    from .translation import enrich_items

    enriched_new = enrich_items(new_items)

    # persist: seen-state, daily archive, rolling latest window, report
    for it in new_items:
        state.setdefault("hashes", {})[it["content_hash"]] = captured_at
    save_seen(state)

    daily_dir = INTEL_DIR / "daily"
    daily_dir.mkdir(parents=True, exist_ok=True)
    # Merge with any earlier same-day archive (multiple runs per day must
    # accumulate, not overwrite).
    daily_path = daily_dir / f"{today}.json"
    merged_daily: dict[str, Any] = {i["item_id"]: i for i in new_items}
    if daily_path.exists():
        try:
            previous = json.loads(daily_path.read_text(encoding="utf-8"))
            for old in previous.get("items") or []:
                merged_daily.setdefault(old["item_id"], old)
        except (ValueError, OSError):
            pass
    daily_items = sorted(
        merged_daily.values(),
        key=lambda i: (i.get("published_at") or i.get("captured_at") or ""),
        reverse=True,
    )
    (daily_dir / f"{today}.json").write_text(
        json.dumps({"date": today, "generated_at": captured_at, "sources": source_reports, "items": daily_items},
                   ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    latest = _load_latest_items()
    merged: dict[str, Any] = {i["item_id"]: i for i in latest}
    for it in new_items:
        merged[it["item_id"]] = it
    cutoff = (_now() - timedelta(days=7)).date().isoformat()
    rolling = [
        i for i in merged.values()
        if (i.get("published_at") or i.get("captured_at") or "")[:10] >= cutoff
    ]
    # Dedupe the rolling window (e.g. same story arriving via a discovery
    # feed after the curated source) and drop losers from daily archives too
    # so the site's merged archive never resurrects a duplicate.
    rolling, rolling_groups = dedupe_items(rolling)
    rolling_removed_ids = {rid for g in rolling_groups for rid in g["removed_ids"]}
    deduped_rolling = len(rolling_removed_ids)
    if rolling_removed_ids:
        daily_dir = INTEL_DIR / "daily"
        for dp in sorted(daily_dir.glob("*.json")):
            try:
                day_data = json.loads(dp.read_text(encoding="utf-8"))
            except (ValueError, OSError):
                continue
            day_items = day_data.get("items") or []
            kept_day = [i for i in day_items if i.get("item_id") not in rolling_removed_ids]
            if len(kept_day) != len(day_items):
                day_data["items"] = kept_day
                dp.write_text(json.dumps(day_data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    rolling.sort(key=lambda i: (i.get("published_at") or i.get("captured_at") or ""), reverse=True)
    rolling = rolling[:_LATEST_CAP]
    # Backfill translation/summary for older rolling items collected before
    # the translation step existed.
    missing = [i for i in rolling if not i.get("title_zh") or not i.get("summary_zh")]
    enriched_backfill = enrich_items(missing) if missing else 0
    # Rebuild extractive summaries deterministically so the rolling window
    # always satisfies summary_flags and the 450-char schema limit.
    from .translation import make_summary
    for it in rolling:
        it.setdefault("title_zh", it.get("title", ""))
        it["summary_zh"] = make_summary(it)
    (INTEL_DIR / "latest.json").write_text(
        json.dumps({"generated_at": captured_at, "window_days": 7, "sources": source_reports, "items": rolling},
                   ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    quality = build_quality_report(
        rolling,
        latest_generated_at=captured_at,
        window_days=7,
        cleanup=read_cleanup_log(),
    )
    write_quality_report(quality)

    from .reports.daily import render_daily_report, render_weekly_digest

    report_md = render_daily_report(new_items, source_reports, generated_at=captured_at, date=today)
    weekly_md = render_weekly_digest(rolling, generated_at=captured_at)
    radar_dir = ROOT / "docs" / "radar"
    radar_dir.mkdir(parents=True, exist_ok=True)
    (radar_dir / "daily-latest.md").write_text(report_md, encoding="utf-8")
    (radar_dir / f"daily-{today}.md").write_text(report_md, encoding="utf-8")
    (radar_dir / "weekly-latest.md").write_text(weekly_md, encoding="utf-8")

    return {**summary, "items": new_items, "dry_run": False, "latest_total": len(rolling),
            "deduped_rolling": deduped_rolling, "quality_passed": quality["passed"],
            "quality_checks": quality["checks"],
            "enriched_new": enriched_new, "enriched_backfill": enriched_backfill}


def _load_latest_items() -> list[dict[str, Any]]:
    path = INTEL_DIR / "latest.json"
    if not path.exists():
        return []
    try:
        return json.loads(path.read_text(encoding="utf-8")).get("items") or []
    except (ValueError, OSError):
        return []
