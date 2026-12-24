"""Cross-module relation graph report (R32, 2026-12-21).

Single source of truth for "how do the five content modules actually connect?".
Edges are derived only from stored data:

    品种 grape   → 产区 region   via grape.typical_regions (curated)
    酒庄 winery  → 产区 region   via winery.parent_ids      (curated)
    知识 article → any module    via article.related_entities (curated)
    情报 intel   → any entity    via intel.entities           (computed by the collector)

Nothing is inferred from text similarity. References that do not resolve are
reported as dangling instead of being dropped, and nodes without any edge are
reported as orphans.

Usage:
    python3 pipelines/relation_report.py            # print summary JSON
    python3 pipelines/relation_report.py --write    # regenerate docs/knowledge/RELATION_REPORT.md
    python3 pipelines/relation_report.py --check    # fail if the stored report is stale
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
SEED = ROOT / "data" / "seed"
INTEL_DIR = ROOT / "data" / "intelligence"
REPORT_PATH = ROOT / "docs" / "knowledge" / "RELATION_REPORT.md"

MODULES = ("grape", "region", "winery", "article", "intel")
MODULE_LABELS = {
    "grape": "品种",
    "region": "产区",
    "winery": "酒庄",
    "article": "知识",
    "intel": "情报",
    "variable": "变量",
    "module": "模块",
    "library": "资料库",
}
RELATION_LABELS = {
    "grape-typical-region": "品种 → 典型产区",
    "winery-located-in": "酒庄 → 母产区",
    "article-related": "知识 → 相关实体",
    "intel-mentions": "情报 → 匹配实体",
}
# related_entities.type values that mean the same node namespace.
TYPE_ALIASES = {"appellation": "region", "country": "region"}


def _read(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def load_grapes() -> list[dict[str, Any]]:
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    from pipelines.grape_coverage import load_grapes as _load

    return _load()


def load_regions() -> list[dict[str, Any]]:
    merged: dict[str, dict[str, Any]] = {}
    for path in sorted(list(SEED.glob("regions*.json")) + list(SEED.glob("appellations*.json"))):
        data = _read(path)
        for entity in data.get("entities", []) if isinstance(data, dict) else []:
            merged[entity["id"]] = entity
    return list(merged.values())


def load_wineries() -> list[dict[str, Any]]:
    merged: dict[str, dict[str, Any]] = {}
    for path in sorted(SEED.glob("wineries*.json")):
        data = _read(path)
        for entity in data.get("entities", []) if isinstance(data, dict) else []:
            merged[entity["id"]] = entity
    return list(merged.values())


def load_articles() -> list[dict[str, Any]]:
    return [_read(p) for p in sorted((SEED / "knowledge").glob("*.json"))]


def load_variables() -> list[dict[str, Any]]:
    data = _read(ROOT / "data" / "curated" / "variables.json")
    return data.get("variables", [])


def load_library() -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    for path in sorted((ROOT / "data" / "content").glob("*.json")):
        data = _read(path)
        if isinstance(data, dict) and data.get("id"):
            items.append(data)
        elif isinstance(data, dict):
            items.extend(data.get("items", []))
    return items


def load_intel() -> list[dict[str, Any]]:
    by_id: dict[str, dict[str, Any]] = {}
    latest = INTEL_DIR / "latest.json"
    if latest.exists():
        for item in _read(latest).get("items", []):
            by_id[item["item_id"]] = item
    daily = INTEL_DIR / "daily"
    if daily.exists():
        for path in sorted(daily.glob("*.json")):
            for item in _read(path).get("items", []):
                by_id.setdefault(item["item_id"], item)
    return sorted(
        by_id.values(),
        key=lambda it: (it.get("published_at") or it.get("captured_at") or "", it["item_id"]),
        reverse=True,
    )


def load_graph() -> dict[str, list[dict[str, Any]]]:
    return {
        "grapes": load_grapes(),
        "regions": load_regions(),
        "wineries": load_wineries(),
        "articles": load_articles(),
        "variables": load_variables(),
        "library": load_library(),
        "intel": load_intel(),
    }


def _node_index(graph: dict[str, list[dict[str, Any]]]) -> dict[str, list[str]]:
    return {
        "grape": [g["id"] for g in graph["grapes"]],
        "region": [r["id"] for r in graph["regions"]],
        "winery": [w["id"] for w in graph["wineries"]],
        "article": [a["id"] for a in graph["articles"]],
        "variable": [v["id"] for v in graph["variables"]],
        "library": [c["id"] for c in graph["library"]],
        "intel": [i["item_id"] for i in graph["intel"]],
        "module": ["viticulture", "winemaking"],
    }


def build_edges(graph: dict[str, list[dict[str, Any]]]) -> list[dict[str, str]]:
    region_ids = {r["id"] for r in graph["regions"]}
    edges: list[dict[str, str]] = []
    seen: set[tuple[str, str, str, str]] = set()

    def add(source_type: str, source_id: str, target_type: str, target_id: str, relation: str) -> None:
        key = (source_type, source_id, target_type, target_id)
        if key in seen:
            return
        seen.add(key)
        edges.append(
            {
                "source_type": source_type,
                "source_id": source_id,
                "target_type": target_type,
                "target_id": target_id,
                "relation": relation,
            }
        )

    for grape in graph["grapes"]:
        for rid in grape.get("typical_regions") or []:
            add("grape", grape["id"], "region", rid, "grape-typical-region")

    for winery in graph["wineries"]:
        for rid in winery.get("parent_ids") or []:
            add("winery", winery["id"], "region", rid, "winery-located-in")

    for article in graph["articles"]:
        for ref in article.get("related_entities") or []:
            target_type = TYPE_ALIASES.get(ref.get("type", ""), ref.get("type", ""))
            add("article", article["id"], target_type, ref.get("id", ""), "article-related")

    for item in graph["intel"]:
        for entity in item.get("entities") or []:
            eid = entity.get("id", "")
            # Entity aliases may resolve to wineries/grapes as well as regions;
            # map by node namespace so links never dangle.
            if eid.startswith("winery-"):
                target_type = "winery"
            elif eid.startswith("grape-"):
                target_type = "grape"
            else:
                target_type = "region"
            add("intel", item["item_id"], target_type, eid, "intel-mentions")

    return edges


def build_report(graph: dict[str, list[dict[str, Any]]]) -> dict[str, Any]:
    index = _node_index(graph)
    known = {(t, i) for t, ids in index.items() for i in ids}
    edges = build_edges(graph)

    per_type = {t: len(ids) for t, ids in index.items()}
    per_relation = Counter(e["relation"] for e in edges)
    dangling = [e for e in edges if (e["target_type"], e["target_id"]) not in known]
    resolved = [e for e in edges if (e["target_type"], e["target_id"]) in known]

    degree: Counter[tuple[str, str]] = Counter()
    for e in resolved:
        degree[(e["source_type"], e["source_id"])] += 1
        degree[(e["target_type"], e["target_id"])] += 1
    orphans: dict[str, list[str]] = {}
    for t in ("grape", "region", "winery", "article", "intel"):
        orphans[t] = sorted(i for i in index[t] if degree[(t, i)] == 0)

    hubs = [
        {"type": t, "id": i, "degree": d}
        for (t, i), d in sorted(degree.items(), key=lambda kv: (-kv[1], kv[0]))
        if d > 0
    ][:10]

    matrix: dict[str, dict[str, int]] = {a: {b: 0 for b in MODULES} for a in MODULES}
    for e in resolved:
        a, b = e["source_type"], e["target_type"]
        if a in MODULES and b in MODULES and a != b:
            matrix[a][b] += 1
            matrix[b][a] += 1

    def coverage(source: str, target: str) -> dict[str, int]:
        # Undirected: the page for either side renders the pair, so a region is
        # "connected to grapes" whether the stored edge is grape→region or not.
        nodes = set(index[source])
        connected: set[str] = set()
        for e in resolved:
            if e["source_type"] == source and e["target_type"] == target:
                connected.add(e["source_id"])
            elif e["source_type"] == target and e["target_type"] == source:
                connected.add(e["target_id"])
        return {"connected": len(connected & nodes), "total": len(nodes)}

    region_ids = set(index["region"])
    grape_region_pairs = {
        (e["source_id"], e["target_id"])
        for e in resolved
        if e["relation"] == "grape-typical-region"
    }
    winery_region_pairs = {
        (e["source_id"], e["target_id"])
        for e in resolved
        if e["relation"] == "winery-located-in"
    }
    article_targets = Counter(e["target_type"] for e in edges if e["source_type"] == "article")
    intel_entities = [e for e in edges if e["source_type"] == "intel"]
    intel_resolved = [e for e in intel_entities if (e["target_type"], e["target_id"]) in known]

    return {
        "generated_from": "data/seed + data/intelligence (no network)",
        "node_counts": per_type,
        "edge_counts": dict(sorted(per_relation.items())),
        "total_edges": len(edges),
        "resolved_edges": len(resolved),
        "dangling_edges": dangling,
        "dangling_count": len(dangling),
        "orphans": orphans,
        "orphan_counts": {t: len(v) for t, v in orphans.items()},
        "hubs": hubs,
        "cross_module_matrix": matrix,
        "coverage": {
            "grape_with_region": coverage("grape", "region"),
            "region_with_grape": coverage("region", "grape"),
            "region_with_winery": coverage("region", "winery"),
            "region_with_intel": coverage("region", "intel"),
            "intel_with_region": coverage("intel", "region"),
        },
        "reciprocal_pairs": {
            "grape_region": len(grape_region_pairs),
            "winery_region": len(winery_region_pairs),
            "note": "UI 从同一对数据双向渲染（品种页列产区、产区页列品种），因此结构上 100% 互惠；此计数是互惠对数。",
        },
        "article_targets": dict(sorted(article_targets.items())),
        "intel_entities": {
            "total": len(intel_entities),
            "resolved": len(intel_resolved),
            "unresolved": len(intel_entities) - len(intel_resolved),
        },
        "known_region_targets": len(region_ids),
    }


def render_report(graph: dict[str, list[dict[str, Any]]], report: dict[str, Any]) -> str:
    lines: list[str] = [
        "# uWine 跨模块关系报告",
        "",
        "> 由 `pipelines/relation_report.py` 从既有种子与情报数据确定性生成，不含网络请求、不含人工推荐。",
        "> 关系只统计数据中明确存在的引用；正文相似度推断不计入。悬空引用与孤儿节点如实列出，不做静默丢弃。",
        "",
        "## 1. 节点与边",
        "",
        "| 类型 | 节点数 |",
        "|---|---:|",
    ]
    for t, n in report["node_counts"].items():
        lines.append(f"| {MODULE_LABELS.get(t, t)} `{t}` | {n} |")
    lines += ["", "| 关系 | 边数 |", "|---|---:|"]
    for rel, n in report["edge_counts"].items():
        lines.append(f"| {RELATION_LABELS.get(rel, rel)} `{rel}` | {n} |")
    lines.append(f"| **合计（去重）** | **{report['total_edges']}** |")

    lines += ["", "## 2. 五模块交叉矩阵（无向互惠计数）", "", "| | 品种 | 产区 | 酒庄 | 知识 | 情报 |", "|---|---:|---:|---:|---:|---:|"]
    for a in MODULES:
        row = [MODULE_LABELS[a]]
        for b in MODULES:
            row.append(str(report["cross_module_matrix"][a][b]) if a != b else "—")
        lines.append("| " + " | ".join(row) + " |")

    lines += ["", "## 3. 覆盖与孤儿", "", "| 指标 | 已连接 | 总数 |", "|---|---:|---:|"]
    for key, cov in report["coverage"].items():
        lines.append(f"| `{key}` | {cov['connected']} | {cov['total']} |")
    lines.append("")
    lines.append("| 模块 | 孤儿节点（无任何入/出边） |")
    lines.append("|---|---:|")
    for t, n in report["orphan_counts"].items():
        lines.append(f"| {MODULE_LABELS[t]} `{t}` | {n} |")
    shown_orphans = []
    for t, ids in report["orphans"].items():
        if ids:
            shown_orphans.append(f"- {MODULE_LABELS[t]}：{ '、'.join(ids[:10]) }{' …' if len(ids) > 10 else ''}")
    if shown_orphans:
        lines += ["", "有孤儿的模块（最多列 10 个）：", "", *shown_orphans]
    else:
        lines += ["", "五个模块均无孤儿节点。"]

    lines += ["", "## 4. 悬空引用", ""]
    if report["dangling_edges"]:
        lines += ["以下引用的目标不在已知节点中（数据治理待修，不做猜测性解析）：", "", "| 来源 | 目标 | 关系 |", "|---|---|---|"]
        for e in report["dangling_edges"][:30]:
            lines.append(f"| `{e['source_type']}:{e['source_id']}` | `{e['target_type']}:{e['target_id']}` | `{e['relation']}` |")
        lines.append(f"\n共 {report['dangling_count']} 条。")
    else:
        lines.append("无：所有引用的目标都能在节点表中找到。")

    lines += ["", "## 5. 枢纽节点（度数 Top 10）", "", "| 类型 | 节点 | 度数 |", "|---|---|---:|"]
    for hub in report["hubs"]:
        lines.append(f"| {MODULE_LABELS.get(hub['type'], hub['type'])} | `{hub['id']}` | {hub['degree']} |")

    lines += [
        "",
        "## 6. 口径与已知缺口",
        "",
        f"- 情报实体引用：{report['intel_entities']['resolved']} / {report['intel_entities']['total']} 可解析到已知节点（产区/国家/酒庄/品种），未解析 {report['intel_entities']['unresolved']} 条（见第 4 节）。",
        f"- 知识文章的 related_entities 目标类型分布：{json.dumps(report['article_targets'], ensure_ascii=False)}。当前知识内容以方法论为主，尚无品种/产区/酒庄的策展引用；关系页只在数据存在时显示。",
        "- 品种↔产区、酒庄↔产区为同一对数据的双向渲染，互惠对数分别为 "
        f"{report['reciprocal_pairs']['grape_region']} 与 {report['reciprocal_pairs']['winery_region']}。",
        "- 不含：正文提及自动匹配、价格/评分/奖项关系、用户行为数据。",
        "",
    ]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="regenerate docs/knowledge/RELATION_REPORT.md")
    parser.add_argument("--check", action="store_true", help="exit 1 when the stored report is stale")
    args = parser.parse_args(argv)
    graph = load_graph()
    report = build_report(graph)
    if args.write:
        REPORT_PATH.write_text(render_report(graph, report), encoding="utf-8")
        print(f"wrote {REPORT_PATH.relative_to(ROOT)} ({report['total_edges']} edges)")
    if args.check:
        expected = render_report(graph, report)
        actual = REPORT_PATH.read_text(encoding="utf-8") if REPORT_PATH.exists() else ""
        if expected != actual:
            print(f"STALE: {REPORT_PATH.relative_to(ROOT)} — run --write", file=sys.stderr)
            return 1
        print("OK: relation report is current")
    if not args.write and not args.check:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
