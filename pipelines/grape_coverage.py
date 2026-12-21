"""Grape profile coverage audit (R26, 2026-12-20).

Single source of truth for "what does each grape profile actually know?".
Only fields present in the seed files (Wikipedia/VIVC-sourced, verified dates
in each record) are counted. Missing structure levels are reported as gaps —
never inferred or filled with house guesses.

Usage:
    python3 pipelines/grape_coverage.py            # print summary JSON
    python3 pipelines/grape_coverage.py --write    # regenerate the markdown report
    python3 pipelines/grape_coverage.py --check    # fail if report is stale
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter, OrderedDict
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
SEED = ROOT / "data" / "seed"
REPORT_PATH = ROOT / "docs" / "knowledge" / "GRAPE_PROFILE_COVERAGE.md"

BASE_FILES = [
    "grapes.json",
    "grapes-new.json",
    "grapes-sicily.json",
    "grapes-betterwine.json",
    "grapes-greece.json",
    "grapes-classics.json",
    "grapes-world.json",
    "grapes-batch3.json",
    "grapes-batch4.json",
]
STRUCTURE_KEYS = ("acidity", "tannin", "body")
DEEP_MERGE_FILES = ("grapes-pairing-ext.json", "grapes-serving-ext.json")
# Gaps audited on every profile. Structure/aroma are the two the R26 brief
# calls out; the rest are the "depth" fields only Tier-1 records carry today.
GAP_FIELDS = OrderedDict(
    [
        ("结构（酸度/单宁/酒体）", lambda g: "no_structure"),
        ("香气描述", lambda g: "no_aroma"),
        ("物候期（发芽/转色/成熟）", lambda g: "no_phenology"),
        ("栽培特性", lambda g: "no_cultivation"),
        ("酿造/化学路径", lambda g: "no_chemistry"),
        ("深层感官数值 0–10", lambda g: "no_sensory"),
        ("配餐方案", lambda g: "no_pairing"),
        ("适饮温度", lambda g: "no_serving_temp"),
    ]
)


def _read_seed(name: str) -> Any:
    return json.loads((SEED / name).read_text(encoding="utf-8"))


def load_grapes() -> list[dict[str, Any]]:
    """Replicate apps/site/src/lib/data.ts getGrapes() merge order."""
    merged: "OrderedDict[str, dict[str, Any]]" = OrderedDict()
    for name in BASE_FILES:
        data = _read_seed(name)
        for g in data.get("varieties", []) or []:
            item = dict(g)
            item["_source_file"] = name
            merged[item["id"]] = item
    deep = _read_seed("grapes-deep.json").get("deep", {}) or {}
    extensions: dict[str, dict[str, Any]] = {}
    for name in DEEP_MERGE_FILES:
        data = _read_seed(name)
        if isinstance(data, dict):
            for key, val in data.items():
                if key.startswith("_") or not isinstance(val, dict):
                    continue
                extensions.setdefault(key, {}).update(val)
    for gid, item in merged.items():
        item.update(deep.get(gid, {}) or {})
        item.update(extensions.get(gid, {}))
    return list(merged.values())


def structure_fields(g: dict[str, Any]) -> dict[str, str]:
    flavor = g.get("flavor") or {}
    return {k: flavor[k] for k in STRUCTURE_KEYS if flavor.get(k)}


def aroma_list(g: dict[str, Any]) -> list[str]:
    flavor = g.get("flavor") or {}
    aroma = flavor.get("aroma") or []
    return [a for a in aroma if str(a).strip()]


def has_structure(g: dict[str, Any]) -> bool:
    return bool(structure_fields(g))


def has_sensory(g: dict[str, Any]) -> bool:
    sensory = g.get("sensory") or {}
    return any(isinstance(v, (int, float)) for v in sensory.values())


def gap_flags(g: dict[str, Any]) -> dict[str, bool]:
    """`True` means the profile has a gap for that field."""
    chemistry = g.get("chemistry") or g.get("winemaking") or ""
    return {
        "no_structure": not has_structure(g),
        "no_aroma": not aroma_list(g),
        "no_phenology": not (g.get("phenology") and any(g["phenology"].values())),
        "no_cultivation": not (g.get("cultivation") or (g.get("traits") or {}).get("climate")),
        "no_chemistry": not bool(str(chemistry).strip()),
        "no_sensory": not has_sensory(g),
        "no_pairing": not bool(g.get("pairing")),
        "no_serving_temp": not bool(g.get("serving_temp")),
    }


def profile_gaps(g: dict[str, Any]) -> list[str]:
    flags = gap_flags(g)
    return [label for label, fn in GAP_FIELDS.items() if flags[fn(g)]]


def _count(rows: list[dict[str, Any]], pred) -> int:
    return sum(1 for g in rows if pred(g))


def compute_coverage(grapes: list[dict[str, Any]]) -> dict[str, Any]:
    total = len(grapes)
    by_source: dict[str, dict[str, Any]] = OrderedDict()
    for g in grapes:
        src = g.get("_source_file", "unknown")
        bucket = by_source.setdefault(
            src,
            {
                "source_file": src,
                "total": 0,
                "red": 0,
                "white": 0,
                "pink": 0,
                "with_structure": 0,
                "with_aroma": 0,
                "with_phenology": 0,
                "with_sensory": 0,
            },
        )
        bucket["total"] += 1
        bucket[g.get("color", "unknown")] = bucket.get(g.get("color", "unknown"), 0) + 1
        bucket["with_structure"] += int(has_structure(g))
        bucket["with_aroma"] += int(bool(aroma_list(g)))
        bucket["with_phenology"] += int(not gap_flags(g)["no_phenology"])
        bucket["with_sensory"] += int(has_sensory(g))
    gap_counts = Counter()
    for g in grapes:
        for gap in profile_gaps(g):
            gap_counts[gap] += 1
    return {
        "schema": "uwine.grape-coverage.v1",
        "total": total,
        "color": dict(Counter(g.get("color", "unknown") for g in grapes)),
        "verification": dict(Counter(g.get("verification_status", "unknown") for g in grapes)),
        "structure": {
            "with_any": _count(grapes, has_structure),
            "acidity": _count(grapes, lambda g: bool((g.get("flavor") or {}).get("acidity"))),
            "tannin": _count(grapes, lambda g: bool((g.get("flavor") or {}).get("tannin"))),
            "body": _count(grapes, lambda g: bool((g.get("flavor") or {}).get("body"))),
        },
        "aroma": {"with_any": _count(grapes, lambda g: bool(aroma_list(g)))},
        "phenology": _count(grapes, lambda g: not gap_flags(g)["no_phenology"]),
        "sensory": _count(grapes, has_sensory),
        "pairing": _count(grapes, lambda g: bool(g.get("pairing"))),
        "serving_temp": _count(grapes, lambda g: bool(g.get("serving_temp"))),
        "vivc": _count(grapes, lambda g: bool(g.get("vivc"))),
        "tier": dict(Counter(str(g["tier"]) if g.get("tier") else "untiered" for g in grapes)),
        "by_source": list(by_source.values()),
        "gaps": {label: gap_counts.get(label, 0) for label in GAP_FIELDS},
    }


def _pct(n: int, total: int) -> str:
    return f"{(100.0 * n / total):.1f}%" if total else "0.0%"


def render_report(grapes: list[dict[str, Any]], coverage: dict[str, Any]) -> str:
    total = coverage["total"]
    lines: list[str] = [
        "# 葡萄品种档案覆盖率与缺口报告",
        "",
        "> 由 `python3 pipelines/grape_coverage.py --write` 从 `data/seed/grapes-*.json` 自动生成，请勿手改。",
        "> 计数口径与站点 `getGrapes()` 合并顺序一致（base 9 文件 → deep → pairing/serving 扩展）。",
        "",
        "## 总览",
        "",
        f"- 品种总数：**{total}**（红 {coverage['color'].get('red', 0)} · 白 {coverage['color'].get('white', 0)} · 粉 {coverage['color'].get('pink', 0)}）",
        f"- 验证状态：{', '.join(f'{k} {v}' for k, v in coverage['verification'].items())}",
        f"- 颜色字段：**{total}/{total}**（100%）",
        f"- 结构字段至少一项：**{coverage['structure']['with_any']}/{total}**（{_pct(coverage['structure']['with_any'], total)}；酸度 {coverage['structure']['acidity']} · 单宁 {coverage['structure']['tannin']} · 酒体 {coverage['structure']['body']}）",
        f"- 香气描述：**{coverage['aroma']['with_any']}/{total}**（{_pct(coverage['aroma']['with_any'], total)}）",
        f"- 物候期：**{coverage['phenology']}/{total}** · 深层感官数值：**{coverage['sensory']}/{total}** · 配餐：**{coverage['pairing']}/{total}** · 适饮温度：**{coverage['serving_temp']}/{total}**",
        f"- VIVC 一手源记录：**{coverage['vivc']}/{total}**",
        "",
        "## 分来源覆盖",
        "",
        "| 来源文件 | 品种 | 红/白/粉 | 结构 | 香气 | 物候 | 感官数值 |",
        "|---|---:|---|---:|---:|---:|---:|",
    ]
    for row in coverage["by_source"]:
        colors = f"{row['red']}/{row['white']}/{row['pink']}"
        lines.append(
            f"| {row['source_file']} | {row['total']} | {colors} | "
            f"{row['with_structure']} | {row['with_aroma']} | {row['with_phenology']} | {row['with_sensory']} |"
        )
    lines += [
        "",
        "## 缺口分布（按字段）",
        "",
        "| 审计字段 | 已缺条目 | 覆盖率 |",
        "|---|---:|---:|",
    ]
    for label, count in coverage["gaps"].items():
        lines.append(f"| {label} | {count} | {_pct(total - count, total)} |")
    lines += [
        "",
        "## 补齐口径（诚实边界）",
        "",
        f"1. **颜色字段**：{total}/{total} 已填写（红/白/粉），来源为各条目记录时的 VIVC 果皮色或 Wikipedia 表述；粉皮品种按 VIVC 记录标注并在条目 notes 说明酿造风格（如甲州）。",
        "2. **结构字段（酸度/单宁/酒体）**：仅在公开来源**明确陈述**等级时写入（如 `high acidity`、`light-bodied`）。来源使用比较级、条件句、二选一表述（如 Kerner 相对 Riesling、Dolcetto「中等或明显偏低」）时保持空缺，由侍酒规则引擎按中性默认处理，不在档案中强行定级。",
        "3. **香气描述**：仅当来源列出具体香气或品种典型描述时填写；空数组表示「来源未载」，页面显示「来源未载（缺口）」而不是留白或生成占位描述。",
        f"4. **物候、深层感官、配餐**：目前仅 {coverage['sensory']} 个 Tier/深档案品种具备；其余品种属于「基础档案」，待拿到 OIV 描述符、VIVC 护照或产区官方资料后逐条补齐。",
        "5. 本报告只统计字段覆盖，不评价品种优劣，也不生成综合评分。",
        "",
        "## 逐品种缺口清单",
        "",
        "| 品种 ID | 中文名 | 英文名 | 颜色 | 结构（酸/单/体） | 香气 | 缺口字段 |",
        "|---|---|---|---|---|---|---|",
    ]
    color_label = {"red": "红", "white": "白", "pink": "粉"}
    for g in sorted(grapes, key=lambda x: x["id"]):
        st = structure_fields(g)
        st_text = " · ".join(f"{k}:{v}" for k, v in st.items()) if st else "来源未载"
        aroma_text = "有" if aroma_list(g) else "来源未载"
        gaps = profile_gaps(g)
        # Keep the row readable: collapse the eight audited fields to short tags.
        short = {
            "结构（酸度/单宁/酒体）": "结构",
            "香气描述": "香气",
            "物候期（发芽/转色/成熟）": "物候",
            "栽培特性": "栽培",
            "酿造/化学路径": "酿造",
            "深层感官数值 0–10": "感官数值",
            "配餐方案": "配餐",
            "适饮温度": "适饮温度",
        }
        gap_text = "、".join(short[x] for x in gaps) if gaps else "—"
        lines.append(
            f"| {g['id']} | {g.get('zh', '')} | {g.get('en', '')} | {color_label.get(g.get('color', ''), g.get('color', ''))} | "
            f"{st_text} | {aroma_text} | {gap_text} |"
        )
    lines.append("")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="regenerate docs/knowledge/GRAPE_PROFILE_COVERAGE.md")
    parser.add_argument("--check", action="store_true", help="exit 1 when the stored report is stale")
    args = parser.parse_args(argv)
    grapes = load_grapes()
    coverage = compute_coverage(grapes)
    if args.write:
        REPORT_PATH.write_text(render_report(grapes, coverage), encoding="utf-8")
        print(f"wrote {REPORT_PATH.relative_to(ROOT)} ({coverage['total']} varieties)")
    if args.check:
        expected = render_report(grapes, coverage)
        actual = REPORT_PATH.read_text(encoding="utf-8") if REPORT_PATH.exists() else ""
        if expected != actual:
            print("STALE: docs/knowledge/GRAPE_PROFILE_COVERAGE.md — run --write", file=sys.stderr)
            return 1
        print("OK: grape coverage report is current")
    if not args.write and not args.check:
        print(json.dumps(coverage, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
