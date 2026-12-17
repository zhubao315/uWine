#!/usr/bin/env python3
"""Make the knowledge graph a readable system instead of a bare link list.

Two problems this fixes:

1. 48 of 73 article relations carried only a machine key
   (`applies_biology_of`). The template renders `relation_zh` when present and
   nothing otherwise, so readers saw a list of chapter titles with no statement
   of *why* they were related. Every relation now carries a Chinese reason.

2. VT-006 (地形) and WM-008 (特殊工艺) had zero inlinks — reachable only by
   searching, never by following the graph. Both are genuinely referenced by
   chapters that already discuss their subject; the back-links were missing.

Run:  python3 scripts/link_system.py          # apply
      python3 scripts/link_system.py --check  # report only
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KB = ROOT / "data" / "seed" / "knowledge"

# (source, target) -> reason shown to the reader. Wording states the nature of
# the dependency, not a summary of either chapter.
RELATION_ZH: dict[tuple[str, str], str] = {
    # --- 葡萄藤生物学是其余各章的前提 ---
    ("VT-002", "VT-001"): "把藤蔓生物学用于选址与定植决策",
    ("VT-003", "VT-001"): "农事历每一项操作都作用于这一章的生理过程",
    ("VT-004", "VT-001"): "气候决定这一章所述生理过程的速率",
    ("VT-005", "VT-001"): "根系与土壤的相互作用支撑这一章的生理过程",
    ("VT-010", "VT-001"): "成熟判断建立在这一章的果实发育之上",
    ("VT-012", "VT-001"): "把生物学原理落到具体产区",

    # --- 葡萄园建立 ---
    ("VT-002", "VT-005"): "定植前必须已知的土壤条件",

    # --- 栽培管理与冠层 ---
    ("VT-003", "VT-010"): "冠层调控直接影响采收时的成熟状态",

    # --- 气候与地形 ---
    ("VT-006", "VT-004"): "地形把宏观气候改写成地块尺度",
    ("VT-006", "VT-005"): "坡度与坡向决定土壤的分布与厚度",
    ("VT-007", "VT-004"): "气候设定了品种选择的边界",
    ("VT-011", "VT-004"): "气候变化改写这一章的气候层级",
    ("VT-011", "VT-010"): "采收窗口随气候移动",
    ("VT-011", "VT-007"): "法规边界限制产区迁移",
    ("VT-012", "VT-004"): "案例展示气候原理在真实产区的作用",
    ("VT-012", "VT-005"): "案例展示土壤与作物的相互作用",

    # --- 法规与认证 ---
    ("VT-007", "VT-009"): "认证体系与实际农事操作之间的差距",

    # --- 病虫害 ---
    ("VT-008", "VT-003"): "冠层管理直接改变病害压力",
    ("VT-008", "VT-009"): "认证规则限制可用物质",
    ("VT-008", "VT-011"): "病害地理分布随气候移动",
    ("VT-008", "WM-011"): "从田间到酿造间的微生物管理连续性",

    # --- 可持续 ---
    ("VT-009", "VT-005"): "改善这一章所述的土壤健康",
    ("VT-009", "VT-003"): "与冠层管理配合实施",
    ("VT-005", "VT-009"): "土壤健康是可持续实践的起点",

    # --- 采收决策 → 酿造 ---
    ("WM-001", "VT-010"): "采收时机决定初始酵母营养状况",
    ("WM-001", "WM-004"): "两个发酵在时间上重叠，需一并考虑",
    ("WM-002", "VT-010"): "种子成熟度决定破溃风险阈值",
    ("WM-002", "WM-001"): "温度控制与发酵过程相互制约",
    ("WM-003", "VT-010"): "采收时机影响香气前体的保留",
    ("WM-003", "WM-001"): "温度控制与发酵过程相互制约",
    ("WM-004", "WM-001"): "温度控制与发酵过程相互制约",
    ("WM-004", "WM-003"): "白葡萄酒语境下的 MLF 决策",

    # --- 熟成 ---
    ("WM-005", "WM-002"): "浸皮形成的单宁结构在桶中继续演化",
    ("WM-005", "WM-009"): "酒泥接触与橡木单宁整合相互加强",

    # --- 起泡酒 ---
    ("WM-006", "WM-001"): "酵母代谢与压力生成直接相关",
    ("WM-006", "WM-009"): "两种方法的酒泥接触动力学对比",

    # --- 甜型与特殊工艺 ---
    ("WM-007", "VT-010"): "贵腐识别本身就是采收决策",
    ("WM-007", "WM-004"): "避开 MLF 以保住酸度平衡",
    ("WM-008", "WM-002"): "常规浸皮与二氧化碳浸渍的对照",
    ("WM-008", "WM-005"): "Flor 与氧化风格都在桶中形成",

    # --- 酒泥与稳定化 ---
    ("WM-009", "WM-001"): "自溶产物来自这一章的代谢路径",
    ("WM-009", "WM-005"): "桶中微氧化与酒泥相互作用叠加",
    ("WM-010", "WM-003"): "沉降澄清与膜过滤在工序上衔接",
    ("WM-010", "WM-009"): "分离酒泥后仍有残余颗粒需处理",

    # --- 微生物 ---
    ("WM-011", "WM-004"): "乳酸菌的双重角色：有益或腐败",
    ("WM-011", "WM-009"): "分离酒泥会重置微生物负载轨迹",

    # --- 案例 ---
    ("WM-012", "VT-012"): "酿造视角与风土视角互补",
    ("WM-012", "WM-001"): "发酵原理在各产区的应用",
}

# Back-links that were missing. Each is justified by subject matter the source
# chapter already covers, not by a desire to balance the graph.
BACKLINKS: dict[str, dict] = {
    # 地形：气候章讨论宏观气候带，地块尺度必须由地形改写。
    "VT-004": {
        "type": "article",
        "id": "VT-006",
        "relation": "modulated_by_topography_of",
        "relation_zh": "同一气候带内，地形决定实际可达的微气候",
    },
    # 特殊工艺：浸皮章已讨论萃取，二氧化碳浸渍是它的对照路径。
    "WM-002": {
        "type": "article",
        "id": "WM-008",
        "relation": "contrasted_with_alternative_maceration_of",
        "relation_zh": "与之对照：不靠浸皮的萃取路径",
    },
}


def load() -> dict[str, dict]:
    out = {}
    for p in sorted(KB.glob("*.json")):
        d = json.loads(p.read_text(encoding="utf-8"))
        out[d["id"]] = d
    return out


def main() -> int:
    check = "--check" in sys.argv
    arts = load()

    labelled = 0
    missing: list[str] = []
    for aid, d in arts.items():
        for r in d.get("related_entities") or []:
            if r.get("type") != "article":
                continue
            key = (aid, r["id"])
            zh = r.get("relation_zh") or RELATION_ZH.get(key)
            if not zh:
                missing.append(f"{aid} → {r['id']} ({r.get('relation')})")
                continue
            if check:
                continue
            if r.get("relation_zh") != zh:
                r["relation_zh"] = zh
                labelled += 1

    added = 0
    for aid, rel in BACKLINKS.items():
        d = arts[aid]
        rels = d.setdefault("related_entities", [])
        if any(r.get("type") == "article" and r.get("id") == rel["id"] for r in rels):
            continue
        if check:
            print(f"  缺回链 {aid} → {rel['id']}")
            continue
        rels.append(rel)
        added += 1

    if missing:
        print(f"仍缺标签 {len(missing)} 条：")
        for m in missing:
            print("   ", m)

    if check:
        print(f"--check：待补标签 {sum(1 for a, d in arts.items() for r in (d.get('related_entities') or []) if r.get('type') == 'article' and not r.get('relation_zh'))} 条")
        return 0

    for aid, d in arts.items():
        p = KB / f"{aid}.json"
        p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"补标签 {labelled} 条，补回链 {added} 条")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())