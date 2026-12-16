"""Daily Wine Radar intelligence digest (Markdown).

Lists freshly collected items with source, date, excerpt and entity tags.
Everything is labelled pending/discovery: items are leads to verify at
the original publisher, not verified facts.
"""
from __future__ import annotations

from typing import Any


def render_daily_report(items: list, sources: list, *, generated_at: str, date: str) -> str:
    lines = [
        f"# Wine Radar 每日情报 — {date}",
        "",
        f"> Generated: {generated_at} · 状态：采集线索（待核验）· 本报告不构成购买、采购或投资建议。",
        "",
        "## 来源状态",
        "",
    ]
    for s in sources:
        if s.get("ok"):
            lines.append(f"- ✅ {s['source_id']}: fetched {s.get('fetched', 0)}, new {s.get('kept', 0)}")
        else:
            lines.append(f"- ❌ {s['source_id']}: FAILED — {s.get('error')}")
    lines += ["", f"## 新条目（{len(items)}）", ""]
    if not items:
        lines.append("_今日无新条目（或全部来源失败，见上）。_")
        lines.append("")
    for it in items:
        entities = "、".join(e["name_zh"] for e in it.get("entities") or []) or "—"
        lines.append(f"### [{it.get('source_id')}] {it.get('title')}")
        lines.append("")
        lines.append(f"- 发布时间: {it.get('published_at') or '（源未提供）'} · 抓取: {it.get('captured_at')}")
        lines.append(f"- 来源: {it.get('publisher')} · [原文链接]({it.get('url')})")
        if it.get("summary_excerpt"):
            lines.append(f"- 摘要（源提供）: {it['summary_excerpt']}")
        lines.append(f"- 关联实体: {entities}")
        lines.append(f"- 状态: 待核验（S1 信息动态线索） · item_id: `{it.get('item_id')}`")
        lines.append("")
    lines += [
        "---",
        "",
        "由 `python3 -m pipelines.cli collect` 自动生成。条目为订阅源标题/摘要线索，",
        "发布为信号前须打开原文核验来源、日期与实体匹配（见 docs/radar/signals.md）。",
        "",
    ]
    return "\n".join(lines)


def render_weekly_digest(items: list, *, generated_at: str) -> str:
    """Rolling 7-day digest grouped by source (weekly rollup of daily leads)."""
    from collections import defaultdict

    by_source: dict[str, list] = defaultdict(list)
    for it in items:
        by_source[it.get("source_id", "?")].append(it)
    lines = [
        "# Wine Radar 周报汇总（近 7 天滚动）",
        "",
        f"> Generated: {generated_at} · 条目为待核验线索（S1），引用前请打开原文核验。",
        f"> 本周窗口条目: {len(items)}",
        "",
    ]
    for source_id in sorted(by_source):
        group = sorted(by_source[source_id], key=lambda i: (i.get("published_at") or ""), reverse=True)
        lines.append(f"## {source_id}（{len(group)} 条）")
        lines.append("")
        for it in group:
            title = it.get("title_zh") or it.get("title", "")
            lines.append(f"- [{(it.get('published_at') or '')[:10]}] {title} — {it.get('publisher', '')}")
        lines.append("")
    lines += [
        "---",
        "",
        "由 `python3 -m pipelines.cli collect` 每日生成（滚动 7 天窗口）。",
        "按来源分组仅为便于复核动线，不代表重要性排序。",
        "",
    ]
    return "\n".join(lines)
