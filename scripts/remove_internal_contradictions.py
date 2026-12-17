#!/usr/bin/env python3
"""Remove claims one chapter states as fact that another chapter refutes.

The corpus contradicts itself in three places. Each case is verifiable from the
corpus alone — no external source needed, which matters because web verification
is currently blocked and I am not going to invent a citation to cover it.

1. Diurnal range has an "ideal range" of 10-15°C (VT-004) while VT-011 states
   plainly that there is no monotonic relation between diurnal range and quality,
   and VT-001 says extreme ranges damage aroma balance. A number presented as an
   optimum implies a threshold that the rest of the corpus denies exists. The
   mechanism (night respiration) is real; the universal optimum is not.

2. VT-012 attributes Mosel's diurnal amplification to slate absorbing "90%+" of
   solar radiation. Absorptivity of a specific rock face is not the same claim as
   "slate makes better wine", and the figure carries no measurement conditions.
   Kept the mechanism, dropped the unsourced precision.

3. WM-008 gives Qvevri burial depth as 5-8m. Burial depth varies widely by
   practice and is not a parameter that generalises; stated as a fixed range it
   reads as a standard.

Run:  python3 scripts/remove_internal_contradictions.py          # apply
      python3 scripts/remove_internal_contradictions.py --check  # report only
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KB = ROOT / "data" / "seed" / "knowledge"

# (article id, old substring, new substring)
FIXES: list[tuple[str, str, str]] = [
    # 1. VT-004 vs VT-011 — the corpus refutes its own "ideal range".
    (
        "VT-004",
        "- **理想范围**：10-15°C\n- **有利机制**：白天光合作用产糖，夜间低温减少呼吸消耗 → 净糖分积累增加",
        "- **有利机制**：白天光合作用产糖，夜间低温减少呼吸消耗 → 净糖分积累增加。"
        "这一机制成立，但不存在普适的「理想温差」数值——部分优质产区温差不显著，"
        "部分大温差产区品质平庸（见第 11 章）",
    ),
    (
        "VT-004",
        "**正确理解**：适度的昼夜温差（10-15°C）较理想，但并非越大越好，需结合品种特性和其他气候因素。",
        "**正确理解**：夜间低温减少呼吸消耗有机制支持，但不存在普适的「理想温差」数值。"
        "温差只是众多变量之一，需结合水分、病害压力与成熟同步性判断。",
    ),
    (
        "VT-004",
        "昼夜温差通过调节呼吸消耗影响净糖分积累，理想范围为10-15°C",
        "夜间低温减少呼吸消耗，有助于净糖分积累与酸度保持；但「理想温差」不存在普适数值，"
        "部分优质产区温差不显著",
    ),
    # 2. VT-012 — unsourced precision on rock absorptivity.
    (
        "VT-012",
        "| **颜色** | 深蓝灰色 | 吸收90%以上太阳辐射 |",
        "| **颜色** | 深蓝灰色 | 色深有利于吸热 |",
    ),
    (
        "VT-012",
        "| **昼夜温差放大** | +3-5°C vs周边 | 促进糖分积累+保持酸度 |",
        "| **昼夜温差放大** | 高于周边平地 | 促进糖分积累、保持酸度 |",
    ),
    (
        "VT-012",
        "摩泽尔板岩吸收90%以上太阳辐射→昼夜温差放大+3-5°C",
        "板岩色深吸热、夜间缓慢放热，使园区昼夜温差高于周边平地；幅度依坡向与地块而异",
    ),
    # 3. WM-008 — burial depth stated as a fixed standard.
    (
        "WM-008",
        "Qvevri陶罐埋入地下5-8m深度可实现昼夜温差<±2°C的稳定环境",
        "Qvevri 深埋地下可形成温度波动极小的稳定环境；具体深度依做法与场地而异，"
        "不是一个可通用的参数",
    ),
]


def main() -> int:
    check = "--check" in sys.argv
    by_id: dict[str, list[tuple[str, str]]] = {}
    for aid, old, new in FIXES:
        by_id.setdefault(aid, []).append((old, new))

    applied = 0
    missing: list[str] = []

    for aid, pairs in by_id.items():
        p = KB / f"{aid}.json"
        d = json.loads(p.read_text(encoding="utf-8"))
        before = json.dumps(d, ensure_ascii=False)
        n = 0

        def fix(o: object) -> object:
            nonlocal n
            if isinstance(o, dict):
                return {k: fix(v) for k, v in o.items()}
            if isinstance(o, list):
                return [fix(v) for v in o]
            if isinstance(o, str):
                for old, new in pairs:
                    if old in o:
                        n += 1
                        o = o.replace(old, new)
                return o
            return o

        fixed = fix(d)
        for old, _ in pairs:
            if old not in before:
                missing.append(f"{aid}: {old[:46]}…")

        applied += n
        after = json.dumps(fixed, ensure_ascii=False, indent=2)
        if not check and after + "\n" != p.read_text(encoding="utf-8"):
            p.write_text(after + "\n", encoding="utf-8")

    print(f"{'待修正' if check else '已修正'} {applied} 处内部矛盾表述")
    if missing:
        print(f"\n未匹配（文本已变动？）{len(missing)} 条：")
        for m in missing:
            print("   ", m)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
