"""Wine Radar quality governance: dedupe, date validity, summary completeness.

Runs over collected intelligence leads (never verified facts) and answers four
questions deterministically:

1. Dedupe   — are there duplicate leads by canonical URL, normalised title or
              near-identical title? (URL + title similarity, Unicode-safe)
2. Dates    — is every lead's publication date present, parseable, not in the
              future and inside the rolling collection window?
3. Summaries— does every lead carry a complete extractive Chinese summary
              (content section + uWine analysis section) and a title_zh?
4. Status   — are signal tier (S1–S4) and verification status (pending /
              verified / disputed / retracted) carried as two separate fields
              and never conflated?

The module is stdlib-only apart from optional PyYAML for the source registry;
it never invents facts or promotes a lead out of `pending`.
"""
from __future__ import annotations

import json
import re
import unicodedata
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Iterable

ROOT = Path(__file__).resolve().parents[1]
INTEL_DIR = ROOT / "data" / "intelligence"
REGISTRY_PATH = ROOT / "data" / "sources" / "registry.yaml"
QUALITY_JSON = INTEL_DIR / "quality-report.json"
QUALITY_MD = ROOT / "docs" / "radar" / "quality-report.md"

ALLOWED_STATUSES = ("pending", "verified", "disputed", "retracted")
ALLOWED_TIERS = ("S1", "S2", "S3", "S4")
SUMMARY_SECTIONS = ("【内容摘要】", "【uWine 专业分析】")
MIN_SUMMARY_LEN = 60
FORBIDDEN_SUMMARY_LABELS = ("待核验", "详情请以原文为准")

FRESHNESS_WINDOW_DAYS = 7
FUTURE_TOLERANCE = timedelta(hours=2)
NEAR_TITLE_THRESHOLD = 0.72

SOURCE_TYPE_LABELS = {
    "official_body": "官方机构",
    "award_organizer": "赛事机构",
    "appellation_authority": "产区机构",
    "professional_media": "专业媒体",
    "commercial_service": "商业服务",
    "social": "发现源",
    "unknown": "其他来源",
}


# --------------------------------------------------------------------------
# small helpers
# --------------------------------------------------------------------------

def parse_iso(value: str | None) -> datetime | None:
    """Parse an ISO-8601 timestamp (Z or offset) to aware UTC datetime."""
    if not value or not isinstance(value, str):
        return None
    text = value.strip()
    if not text:
        return None
    try:
        dt = datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def _iso(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _is_discovery(item: dict[str, Any]) -> bool:
    return str(item.get("source_id", "")).startswith("src-google-news")


_GENERIC_SUFFIX_RE = re.compile(r"\s+[-–—|·]\s+[^-–—|·]{1,32}$")


def normalize_title(
    title: str | None,
    publisher: str | None = None,
    *,
    allow_generic_suffix: bool = False,
) -> str:
    """Normalise a title for duplicate comparison.

    - strips a trailing " - Publisher" suffix when it matches the item's
      known publisher (case-insensitive)
    - for discovery feeds only (Google News style "Headline - Publisher"),
      also strips an unknown short trailing " - Publisher" suffix
    - NFKC + lowercase + Unicode punctuation collapsed to single spaces
    - CJK characters are kept (no diacritic stripping: "Rosé" != "Rose")

    Generic suffix stripping is deliberately NOT applied to curated feeds:
    "Series - part one" vs "Series - part two" are different articles.
    """
    text = unicodedata.normalize("NFKC", (title or "").strip())
    pub = (publisher or "").strip()
    if pub:
        lower = text.lower()
        for sep in (" - ", " – ", " — ", " | ", " · "):
            suffix = (sep + pub).lower()
            if lower.endswith(suffix):
                text = text[: -len(suffix)]
                break
    if allow_generic_suffix:
        text = _GENERIC_SUFFIX_RE.sub("", text)
    text = text.lower()
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"[^\w\u4e00-\u9fff]+", " ", text, flags=re.UNICODE)
    return text.strip()


def title_signature(item: dict[str, Any]) -> str:
    return normalize_title(
        item.get("title", ""),
        item.get("publisher"),
        allow_generic_suffix=_is_discovery(item),
    )


def title_ngrams(norm: str) -> set[str]:
    compact = norm.replace(" ", "")
    if len(compact) < 2:
        return {compact} if compact else set()
    return {compact[i : i + 2] for i in range(len(compact) - 1)}


def title_similarity(a: dict[str, Any], b: dict[str, Any]) -> float:
    """Similarity in [0, 1] using char-bigram + word Jaccard (CJK safe)."""
    na, nb = title_signature(a), title_signature(b)
    if not na or not nb:
        return 0.0
    if na == nb:
        return 1.0
    ga, gb = title_ngrams(na), title_ngrams(nb)
    bigram = len(ga & gb) / len(ga | gb) if (ga | gb) else 0.0
    wa, wb = set(na.split()), set(nb.split())
    word = len(wa & wb) / len(wa | wb) if (wa | wb) else 0.0
    return max(bigram, word)


def _canonical_url(item: dict[str, Any]) -> str:
    return str(item.get("canonical_url") or item.get("url") or "").strip().lower()


def _item_key(item: dict[str, Any]) -> str:
    return str(item.get("item_id") or "")


def keeper_rank(item: dict[str, Any]) -> tuple:
    """Lower is better: curated source > discovery, complete summary, earliest
    capture, earliest publication, then item_id for determinism."""
    completeness = len(item.get("summary_zh") or "") + len(item.get("summary_excerpt") or "")
    return (
        1 if _is_discovery(item) else 0,
        -completeness,
        str(item.get("captured_at") or ""),
        str(item.get("published_at") or ""),
        _item_key(item),
    )


# --------------------------------------------------------------------------
# duplicate detection
# --------------------------------------------------------------------------

class _UnionFind:
    def __init__(self, n: int) -> None:
        self.parent = list(range(n))

    def find(self, x: int) -> int:
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def union(self, a: int, b: int) -> None:
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.parent[rb] = ra


def find_duplicate_groups(
    items: Iterable[dict[str, Any]],
    *,
    threshold: float = NEAR_TITLE_THRESHOLD,
) -> list[dict[str, Any]]:
    """Return duplicate clusters (size >= 2) with keeper + removed ids.

    Ordering is deterministic: sorted by keeper item_id.
    """
    rows = list(items)
    n = len(rows)
    if n < 2:
        return []
    uf = _UnionFind(n)
    url_hits: set[int] = set()
    title_hits: set[int] = set()

    # 1) canonical URL
    by_url: dict[str, list[int]] = defaultdict(list)
    for idx, it in enumerate(rows):
        url = _canonical_url(it)
        if url:
            by_url[url].append(idx)
    for idxs in by_url.values():
        if len(idxs) > 1:
            for i in idxs:
                url_hits.add(i)
                uf.union(idxs[0], i)

    # 2) normalised exact title
    by_sig: dict[str, list[int]] = defaultdict(list)
    for idx, it in enumerate(rows):
        sig = title_signature(it)
        if sig:
            by_sig[sig].append(idx)
    for idxs in by_sig.values():
        if len(idxs) > 1:
            for i in idxs:
                title_hits.add(i)
                uf.union(idxs[0], i)

    # 3) near-title similarity (skip pairs already in same cluster)
    sigs = [title_signature(it) for it in rows]
    grams = [title_ngrams(s) for s in sigs]
    for i in range(n):
        if not sigs[i]:
            continue
        for j in range(i + 1, n):
            if not sigs[j] or uf.find(i) == uf.find(j):
                continue
            # cheap length guards before computing similarity
            li, lj = len(sigs[i]), len(sigs[j])
            if abs(li - lj) > max(12, int(0.6 * max(li, lj))):
                continue
            if not (grams[i] & grams[j]):
                continue
            if title_similarity(rows[i], rows[j]) >= threshold:
                uf.union(i, j)

    clusters: dict[int, list[int]] = defaultdict(list)
    for idx in range(n):
        clusters[uf.find(idx)].append(idx)

    groups: list[dict[str, Any]] = []
    for idxs in clusters.values():
        if len(idxs) < 2:
            continue
        members = sorted((rows[i] for i in idxs), key=keeper_rank)
        keeper = members[0]
        removed = sorted(_item_key(m) for m in members[1:])
        idx_set = set(idxs)
        if idxs[0] in url_hits and any(i in url_hits for i in idxs):
            # confirm URL actually repeats inside this cluster
            urls = Counter(_canonical_url(rows[i]) for i in idxs if _canonical_url(rows[i]))
            reason = "url" if any(c > 1 for c in urls.values()) else "near_title"
        elif any(i in title_hits for i in idxs):
            sigs_in = Counter(sigs[i] for i in idxs if sigs[i])
            reason = "title" if any(c > 1 for c in sigs_in.values()) else "near_title"
        else:
            reason = "near_title"
        max_sim = 1.0 if reason in ("url", "title") else 0.0
        if reason == "near_title":
            for a in range(len(idxs)):
                for b in range(a + 1, len(idxs)):
                    max_sim = max(max_sim, title_similarity(rows[idxs[a]], rows[idxs[b]]))
        groups.append({
            "reason": reason,
            "keeper_id": _item_key(keeper),
            "removed_ids": removed,
            "similarity": round(max_sim, 3),
            "titles": [
                {
                    "item_id": _item_key(m),
                    "title": m.get("title", ""),
                    "source_id": m.get("source_id", ""),
                }
                for m in members
            ],
        })
    groups.sort(key=lambda g: g["keeper_id"])
    return groups


def dedupe_items(
    items: Iterable[dict[str, Any]],
    *,
    threshold: float = NEAR_TITLE_THRESHOLD,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Return (kept_items, groups). Preserves the original order of kept items."""
    rows = list(items)
    groups = find_duplicate_groups(rows, threshold=threshold)
    removed_ids = {rid for g in groups for rid in g["removed_ids"]}
    kept = [it for it in rows if _item_key(it) not in removed_ids]
    return kept, groups


# --------------------------------------------------------------------------
# date / summary / status checks
# --------------------------------------------------------------------------

def date_status(
    item: dict[str, Any],
    reference: datetime,
    *,
    window_days: int = FRESHNESS_WINDOW_DAYS,
) -> str:
    """Classify an item's publication date relative to a collection reference."""
    published = parse_iso(item.get("published_at"))
    if published is None:
        return "missing" if not item.get("published_at") else "invalid"
    if published > reference + FUTURE_TOLERANCE:
        return "future"
    cutoff = (reference - timedelta(days=window_days)).date()
    if published.date() < cutoff:
        return "outside_window"
    return "valid"


def summary_flags(item: dict[str, Any]) -> list[str]:
    """Return completeness flags for a lead's Chinese summary metadata."""
    flags: list[str] = []
    summary = (item.get("summary_zh") or "").strip()
    if not summary:
        flags.append("missing")
    else:
        for sec in SUMMARY_SECTIONS:
            if sec not in summary:
                flags.append(f"missing_section:{sec}")
        if len(summary) < MIN_SUMMARY_LEN:
            flags.append("too_short")
        if any(bad in summary for bad in FORBIDDEN_SUMMARY_LABELS):
            flags.append("forbidden_label")
    if not (item.get("title_zh") or "").strip():
        flags.append("missing_title_zh")
    return flags


def load_registry(path: Path = REGISTRY_PATH) -> dict[str, dict[str, Any]]:
    """Load data/sources/registry.yaml into a source_id -> metadata map."""
    try:
        raw = path.read_text(encoding="utf-8")
    except OSError:
        return {}
    try:
        import yaml  # type: ignore
        data = yaml.safe_load(raw) or {}
        rows = data.get("sources") or []
    except Exception:
        # Minimal fallback: return empty metadata rather than crashing checks.
        return {}
    meta: dict[str, dict[str, Any]] = {}
    for row in rows:
        sid = row.get("source_id")
        if not sid:
            continue
        stype = str(row.get("type") or "unknown")
        meta[str(sid)] = {
            "source_id": str(sid),
            "name": row.get("name") or str(sid),
            "type": stype,
            "type_label": SOURCE_TYPE_LABELS.get(stype, stype),
            "authority_level": row.get("authority_level"),
            "domain": row.get("domain"),
            "collection_method": row.get("collection_method"),
        }
    return meta


# --------------------------------------------------------------------------
# report building
# --------------------------------------------------------------------------

def build_quality_report(
    items: Iterable[dict[str, Any]],
    *,
    latest_generated_at: str | None = None,
    window_days: int = FRESHNESS_WINDOW_DAYS,
    registry: dict[str, dict[str, Any]] | None = None,
    cleanup: dict[str, Any] | None = None,
    report_generated_at: datetime | None = None,
) -> dict[str, Any]:
    """Compute the quality report for a set of collected leads."""
    rows = list(items)
    meta = registry if registry is not None else load_registry()
    reference = parse_iso(latest_generated_at) or datetime.now(timezone.utc)
    generated_at = report_generated_at or datetime.now(timezone.utc)

    dup_groups = find_duplicate_groups(rows)
    dup_ids = sorted(rid for g in dup_groups for rid in g["removed_ids"])

    date_buckets: dict[str, list[str]] = {
        "missing": [], "invalid": [], "future": [], "outside_window": [], "valid": [],
    }
    for it in rows:
        date_buckets[date_status(it, reference, window_days=window_days)].append(_item_key(it))

    summary_bad: list[dict[str, Any]] = []
    complete_summaries = 0
    lengths: list[int] = []
    for it in rows:
        flags = summary_flags(it)
        if flags:
            summary_bad.append({"item_id": _item_key(it), "flags": flags})
        else:
            complete_summaries += 1
        if it.get("summary_zh"):
            lengths.append(len(it["summary_zh"].strip()))

    status_dist = Counter(str(it.get("status") or "") for it in rows)
    tier_dist = Counter(str(it.get("tier") or "") for it in rows)
    bad_status = sorted(_item_key(it) for it in rows if it.get("status") not in ALLOWED_STATUSES)
    bad_tier = sorted(_item_key(it) for it in rows if it.get("tier") not in ALLOWED_TIERS)

    source_counts = Counter(str(it.get("source_id") or "") for it in rows)
    source_ids = sorted(set(meta) | set(source_counts))
    sources: dict[str, dict[str, Any]] = {}
    for sid in source_ids:
        info = meta.get(sid, {})
        stype = info.get("type", "unknown")
        sources[sid] = {
            "source_id": sid,
            "name": info.get("name") or sid,
            "type": stype,
            "type_label": info.get("type_label") or SOURCE_TYPE_LABELS.get(stype, "其他来源"),
            "authority_level": info.get("authority_level"),
            "domain": info.get("domain"),
            "items": source_counts.get(sid, 0),
        }

    tagged = sum(1 for it in rows if it.get("entities"))
    total = len(rows)
    date_valid = len(date_buckets["valid"])
    summary_complete = complete_summaries
    checks = {
        "duplicates": "pass" if not dup_groups else "fail",
        "dates": "pass" if date_valid == total else "fail",
        "summaries": "pass" if summary_complete == total else "fail",
        "status_tier": "pass" if (not bad_status and not bad_tier) else "fail",
    }
    passed = all(v == "pass" for v in checks.values())

    report: dict[str, Any] = {
        "schema": "uwine.radar-quality.v1",
        "generated_at": _iso(generated_at),
        "based_on": {
            "latest_generated_at": _iso(reference),
            "window_days": window_days,
            "window_start": (reference - timedelta(days=window_days)).date().isoformat(),
            "window_end": reference.date().isoformat(),
        },
        "totals": {
            "items": total,
            "active_sources": sum(1 for s in sources.values() if s["items"] > 0),
            "entities_tagged": tagged,
            "entity_coverage": round(tagged / total, 3) if total else 0.0,
        },
        "checks": checks,
        "passed": passed,
        "duplicates": {
            "groups": dup_groups,
            "group_count": len(dup_groups),
            "duplicate_item_ids": dup_ids,
            "url_groups": sum(1 for g in dup_groups if g["reason"] == "url"),
            "title_groups": sum(1 for g in dup_groups if g["reason"] == "title"),
            "near_title_groups": sum(1 for g in dup_groups if g["reason"] == "near_title"),
            "threshold": NEAR_TITLE_THRESHOLD,
        },
        "dates": {
            "valid": date_valid,
            "missing": len(date_buckets["missing"]),
            "invalid": len(date_buckets["invalid"]),
            "future": len(date_buckets["future"]),
            "outside_window": len(date_buckets["outside_window"]),
            "issue_item_ids": sorted(
                date_buckets["missing"] + date_buckets["invalid"]
                + date_buckets["future"] + date_buckets["outside_window"]
            ),
        },
        "summaries": {
            "complete": summary_complete,
            "incomplete": len(summary_bad),
            "completion_rate": round(summary_complete / total, 3) if total else 0.0,
            "min_length": min(lengths) if lengths else 0,
            "avg_length": round(sum(lengths) / len(lengths)) if lengths else 0,
            "required_sections": list(SUMMARY_SECTIONS),
            "issue_items": summary_bad,
        },
        "status_tier": {
            "status_distribution": dict(sorted(status_dist.items())),
            "tier_distribution": dict(sorted(tier_dist.items())),
            "allowed_statuses": list(ALLOWED_STATUSES),
            "allowed_tiers": list(ALLOWED_TIERS),
            "invalid_status_item_ids": bad_status,
            "invalid_tier_item_ids": bad_tier,
            "separation_note": "信号分级 S1–S4 是信号等级，核验状态是 pending/verified/disputed/retracted，两者独立字段、独立展示。",
        },
        "sources": sources,
    }
    if cleanup:
        report["cleanup"] = cleanup
    return report


def render_quality_markdown(report: dict[str, Any]) -> str:
    """Render the report as a human-readable Markdown document."""
    t = report.get("totals", {})
    d = report.get("dates", {})
    s = report.get("summaries", {})
    dup = report.get("duplicates", {})
    st = report.get("status_tier", {})
    based = report.get("based_on", {})
    lines = [
        "# Wine Radar 数据质量报告",
        "",
        f"> 生成时间：{report.get('generated_at')} · 依据 latest.json 生成于 {based.get('latest_generated_at')}（{based.get('window_days')} 天窗口：{based.get('window_start')} → {based.get('window_end')}）",
        "> 本报告由 `python3 -m pipelines.cli radar-quality` 自动生成；条目均为采集线索（非已核验事实）。",
        "",
        "## 检查结果",
        "",
        "| 检查项 | 结果 | 说明 |",
        "|---|---|---|",
        f"| URL / 标题去重 | {'✅ pass' if report['checks']['duplicates'] == 'pass' else '❌ fail'} | 重复组 {dup.get('group_count', 0)}（URL {dup.get('url_groups', 0)} · 标题 {dup.get('title_groups', 0)} · 近似标题 {dup.get('near_title_groups', 0)}） |",
        f"| 发布日期有效性 | {'✅ pass' if report['checks']['dates'] == 'pass' else '❌ fail'} | 有效 {d.get('valid', 0)} / {t.get('items', 0)}（缺失 {d.get('missing', 0)} · 无法解析 {d.get('invalid', 0)} · 未来 {d.get('future', 0)} · 超窗 {d.get('outside_window', 0)}） |",
        f"| 摘要完整性 | {'✅ pass' if report['checks']['summaries'] == 'pass' else '❌ fail'} | 完整 {s.get('complete', 0)} / {t.get('items', 0)}（{round(100 * s.get('completion_rate', 0), 1)}%）· 最短 {s.get('min_length', 0)} 字 · 均长 {s.get('avg_length', 0)} 字 |",
        f"| 状态/分级分离 | {'✅ pass' if report['checks']['status_tier'] == 'pass' else '❌ fail'} | 核验状态 {st.get('status_distribution', {})} · 信号分级 {st.get('tier_distribution', {})} |",
        "",
        "**总览**：条目 {items} 条 · 活跃来源 {sources} 个 · 实体标注 {tagged} 条（覆盖 {cov}%）。".format(
            items=t.get("items", 0),
            sources=t.get("active_sources", 0),
            tagged=t.get("entities_tagged", 0),
            cov=round(100 * t.get("entity_coverage", 0), 1),
        ),
        "",
    ]
    if dup.get("groups"):
        lines += ["## 去重明细", ""]
        for g in dup["groups"]:
            lines.append(
                f"- [{g['reason']} · 相似度 {g['similarity']}] 保留 `{g['keeper_id']}`，移除 "
                + "、".join(f"`{i}`" for i in g["removed_ids"])
            )
        lines.append("")

    lines += [
        "## 口径说明",
        "",
        "- **去重**：canonical URL 相同、去标点/大小写/发布方后缀后的标题相同，或字符二元组/词 Jaccard 相似度 ≥ "
        f"{dup.get('threshold', NEAR_TITLE_THRESHOLD)} 视为近似重复；保留优先级：非发现源 > 摘要更完整 > 更早抓取。",
        "- **日期有效性**：`published_at` 必须可解析、不晚于采集参考时间（容差 2 小时）、且不早于采集日前 7 天；缺失/未来/超窗条目会在报告中逐条列出。",
        "- **摘要质量**：`summary_zh` 必须同时含 `【内容摘要】` 与 `【uWine 专业分析】`、长度 ≥ 60 字且不含禁用占位措辞；否则列出 item_id。",
        "- **状态与分级**：S1–S4 表示信号等级（内容属性），`pending`/`verified`/`disputed`/`retracted` 表示核验状态（流程属性）；页面分开展示，不互相替代。",
        "- **来源徽章**：按 `data/sources/registry.yaml` 的 `type` 映射（官方机构 / 专业媒体 / 赛事机构 / 产区机构 / 商业服务 / 发现源）。",
        "",
    ]
    cleanup = report.get("cleanup")
    if cleanup:
        lines += [
            "## 清理记录",
            "",
            f"- 执行时间：{cleanup.get('applied_at')}",
            f"- 移除过期/超窗条目：{cleanup.get('removed_stale', 0)} 条（逐文件计数）",
            f"- 移除日期无效条目：{cleanup.get('removed_invalid_date', 0)} 条（逐文件计数）",
            f"- 移除重复条目：{cleanup.get('removed_duplicates', 0)} 条",
        ]
        dup_ids = cleanup.get("duplicate_removed_ids") or []
        if dup_ids:
            lines.append("- 移除的重复条目：" + "、".join(f"`{i}`" for i in dup_ids))
        lines += [
            f"- 涉及文件：{', '.join(cleanup.get('files_touched', [])) or '—'}",
            "",
        ]
    lines += [
        "## 复核命令",
        "",
        "```bash",
        "python3 -m pipelines.cli radar-quality            # 重新生成报告",
        "python3 -m pipelines.cli radar-quality --fix      # 清理过期/重复条目后再生成报告",
        "python3 -m unittest discover -s tests -p 'test_radar_quality.py' -v   # 质量门测试",
        "```",
        "",
    ]
    return "\n".join(lines)


def read_cleanup_log() -> dict[str, Any] | None:
    """Read the cleanup block from an existing quality report (if any)."""
    if not QUALITY_JSON.exists():
        return None
    try:
        data = json.loads(QUALITY_JSON.read_text(encoding="utf-8"))
    except (ValueError, OSError):
        return None
    cleanup = data.get("cleanup")
    return cleanup if isinstance(cleanup, dict) else None


def write_quality_report(report: dict[str, Any]) -> tuple[Path, Path]:
    """Write data/intelligence/quality-report.json and docs/radar/quality-report.md."""
    QUALITY_JSON.parent.mkdir(parents=True, exist_ok=True)
    QUALITY_JSON.write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    QUALITY_MD.parent.mkdir(parents=True, exist_ok=True)
    QUALITY_MD.write_text(render_quality_markdown(report), encoding="utf-8")
    return QUALITY_JSON, QUALITY_MD


def write_report_for_latest(
    latest_path: Path = INTEL_DIR / "latest.json",
    *,
    preserve_cleanup: bool = True,
    report_generated_at: datetime | None = None,
) -> dict[str, Any]:
    """Convenience wrapper: load latest.json, build + write report."""
    data = json.loads(latest_path.read_text(encoding="utf-8"))
    items = data.get("items") or []
    cleanup = read_cleanup_log() if preserve_cleanup else None
    report = build_quality_report(
        items,
        latest_generated_at=data.get("generated_at"),
        window_days=int(data.get("window_days") or FRESHNESS_WINDOW_DAYS),
        cleanup=cleanup,
        report_generated_at=report_generated_at,
    )
    write_quality_report(report)
    return report


# --------------------------------------------------------------------------
# cleanup of stored archives (explicit --fix only)
# --------------------------------------------------------------------------

def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def clean_intelligence(
    *,
    intel_dir: Path = INTEL_DIR,
    window_days: int = FRESHNESS_WINDOW_DAYS,
    now: datetime | None = None,
) -> dict[str, Any]:
    """Remove stale / date-invalid / duplicate leads from stored archives.

    - Daily files: validity is judged relative to that file's own
      `generated_at` (so an item fresh on its capture day is kept even if it
      is older than 7 days today).
    - latest.json: validity judged relative to its `generated_at`.
    - Duplicates: detected across the union of daily items + latest items;
      loser ids are removed from every file.
    Idempotent: a second run removes 0 items.
    """
    now = now or datetime.now(timezone.utc)
    daily_paths = sorted((intel_dir / "daily").glob("*.json"))
    latest_path = intel_dir / "latest.json"

    removed_stale = 0
    removed_invalid_date = 0
    removed_duplicates = 0
    removed_stale_ids: list[str] = []
    removed_invalid_ids: list[str] = []
    removed_duplicate_ids: list[str] = []
    daily_data: dict[Path, dict[str, Any]] = {}
    files_touched: set[str] = set()

    for path in daily_paths:
        data = _load_json(path)
        ref = parse_iso(data.get("generated_at")) or now
        kept: list[dict[str, Any]] = []
        for it in data.get("items") or []:
            status = date_status(it, ref, window_days=window_days)
            if status == "valid":
                kept.append(it)
            elif status == "outside_window":
                removed_stale += 1
                removed_stale_ids.append(_item_key(it))
            else:
                removed_invalid_date += 1
                removed_invalid_ids.append(_item_key(it))
        if len(kept) != len(data.get("items") or []):
            files_touched.add(str(path.relative_to(intel_dir)))
        data["items"] = kept
        daily_data[path] = data

    latest_data: dict[str, Any] | None = None
    if latest_path.exists():
        latest_data = _load_json(latest_path)
        ref = parse_iso(latest_data.get("generated_at")) or now
        kept = []
        for it in latest_data.get("items") or []:
            status = date_status(it, ref, window_days=window_days)
            if status == "valid":
                kept.append(it)
            elif status == "outside_window":
                removed_stale += 1
                removed_stale_ids.append(_item_key(it))
            else:
                removed_invalid_date += 1
                removed_invalid_ids.append(_item_key(it))
        if len(kept) != len(latest_data.get("items") or []):
            files_touched.add("latest.json")
        latest_data["items"] = kept

    # Global duplicate pass over the union of stored items.
    union: dict[str, dict[str, Any]] = {}
    for data in daily_data.values():
        for it in data.get("items") or []:
            union.setdefault(_item_key(it), it)
    if latest_data:
        for it in latest_data.get("items") or []:
            union.setdefault(_item_key(it), it)
    _kept, groups = dedupe_items(union.values())
    dup_removed: set[str] = set()
    for g in groups:
        for rid in g["removed_ids"]:
            if rid in union:
                dup_removed.add(rid)
                removed_duplicates += 1
                removed_duplicate_ids.append(rid)

    if dup_removed:
        for path, data in daily_data.items():
            before = len(data.get("items") or [])
            data["items"] = [it for it in data.get("items") or [] if _item_key(it) not in dup_removed]
            if len(data["items"]) != before:
                files_touched.add(str(path.relative_to(intel_dir)))
        if latest_data:
            before = len(latest_data.get("items") or [])
            latest_data["items"] = [it for it in latest_data.get("items") or [] if _item_key(it) not in dup_removed]
            if len(latest_data["items"]) != before:
                files_touched.add("latest.json")

    # Persist
    for path, data in daily_data.items():
        if str(path.relative_to(intel_dir)) in files_touched:
            path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if latest_data is not None and "latest.json" in files_touched:
        latest_path.write_text(json.dumps(latest_data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    return {
        "applied_at": _iso(now),
        "removed_stale": removed_stale,
        "removed_invalid_date": removed_invalid_date,
        "removed_duplicates": removed_duplicates,
        "files_touched": sorted(files_touched),
        "duplicate_removed_ids": sorted(removed_duplicate_ids),
        "invalid_date_removed_ids": sorted(removed_invalid_ids)[:50],
        "sample_removed_ids": (removed_stale_ids + removed_invalid_ids + removed_duplicate_ids)[:20],
    }
