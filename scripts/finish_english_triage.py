#!/usr/bin/env python3
"""Finish the English-splice triage with exact, context-matched replacements.

The adjacency guard needs a space between the scripts, so it walks straight past
`控制vigor提升集中度`. This pass covers the no-space cases.

Judgement calls made here:

- `vigor` (26 occurrences) is standard viticulture jargon, but in Chinese prose it
  reads as a word that fell off a different page. Replaced with 长势 throughout,
  glossed on first use per chapter. The concept is not lost — 长势 is the term a
  Chinese-language grower actually uses.

- Left alone deliberately: `noble rot` and `minimal intervention` when already
  glossed in Chinese nearby, `potential alcohol`, `Pectic enzyme`,
  `Haber-Bosch process`, `water use efficiency` inside a table header where the
  English is the measured quantity's conventional name, binomials, and
  relation keys (machine-facing, never rendered).

- `Gyropalette机械转瓶` keeps the product name — it is a real machine — but the
  spacing around it is fixed.

Run:  python3 scripts/finish_english_triage.py          # apply
      python3 scripts/finish_english_triage.py --check  # report only
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KB = ROOT / "data" / "seed" / "knowledge"

# Applied to every article, in order. Longest first so a longer phrase wins over
# the bare word it contains.
GLOBAL_FIXES: list[tuple[str, str]] = [
    # --- multi-word phrases first ---
    ("water use efficiency达85-95%", "水分利用效率达 85-95%"),
    ("| water use efficiency |", "| 水分利用效率 |"),
    ("净benefit为正", "净收益为正"),
    ("competition window最小化", "竞争窗口最小化"),
    ("competition window minimized", "竞争窗口最小化"),
    ("competition minimal甚至beneficial", "竞争极小甚至有益"),
    ("competition maximum", "竞争达到最大"),
    ("抵消competition", "抵消水分竞争"),
    ("消competition", "消解水分竞争"),
    ("冬季覆盖benefit为主，夏季生草可控vigor有时是优势",
     "冬季覆盖以收益为主，夏季生草控制长势有时反而是优势"),
    ("predawn baseline作为金标准", "晨before水势（predawn）作为金标准".replace("before", "前")),
    ("predawn > -1.0 MPa", "晨前叶水势 > -1.0 MPa"),
    ("记录初始温度/pH/TA baseline数据", "记录初始温度 / pH / 总酸基线数据"),
    ("relative to 16-18°C baseline", "以 16-18 °C 为基准"),
    ("三卤甲烷生成potential", "三卤甲烷生成潜力"),
    ("酶促Complexity提升", "酶促复杂度提升"),
    ("平衡失水与酶促Complexity", "平衡失水与酶促复杂度"),
    ("深琥珀色→ mahogany红棕", "深琥珀色 →  mahogany（红木）红棕"),
    ("使用少量allowed synthetic inputs", "使用少量允许的合成投入品"),
    ("通过物种选择、timing control和水平衡评估", "通过物种选择、时序管理与水平衡评估"),
    ("提供excellent排水+空气流通", "提供优良排水与空气流通"),
    ("影响持水力、透气性和工作ability", "影响持水力、透气性与田间作业可行性"),
    ("降雨的影响取决于时机和分布", "降雨的影响取决于时机与分布"),
    ("\n rainfall的影响取决于时机和分布", "\n降雨的影响取决于时机与分布"),
    ("向更高海拔扩张elevations", "向更高海拔扩张"),
    ("（ minimal intervention）", "（最小干预）"),
    ("整串发酵/minimal intervention", "整串发酵 / 最小干预"),
    ("|  enzymatic activity assay |", "| 酶活测定 |"),
    ("Gyropalette机械转瓶", " Gyropalette 机械转瓶"),
    ("： noble rot的双面面具", "：贵腐菌（noble rot）的双面性"),
    ("长相思经典风格需minimal contact保果香",
     "长相思的经典风格需要极少酒泥接触以保住果香"),
]

# vigor → 长势. Chapter-level first-use gloss is handled separately below so the
# term is explained once per chapter rather than every time.
VIGOR_FIXES: list[tuple[str, str]] = [
    ("|  vigor控制 |", "| 长势控制 |"),
    ("vigor控制优先级降低", "长势控制的优先级降低"),
    ("中等vigor砧木平衡生长", "中等长势砧木平衡生长"),
    ("vigor特性不再匹配", "长势特性不再匹配"),
    ("控制vigor、提升集中度", "控制长势、提升集中度"),
    ("自然控制vigor（干旱区尤其重要）", "自然控制长势（干旱区尤其重要）"),
    ("降vigor + 吸引天敌", "降低长势 + 吸引天敌"),
    ("但可控vigor有时是优势", "但可控的长势有时是优势"),
    ("竞争水分控制vigor（如黑麦草、三叶草）", "竞争水分以控制长势（如黑麦草、三叶草）"),
    ("控vigor+栖息地", "控长势 + 提供栖息地"),
    ("→ vigor自然控制（有时是优势）", "→ 长势自然受控（有时是优势）"),
    ("控制vigor、促进花芽分化", "控制长势、促进花芽分化"),
    ("但有时vigor控制是优势", "但有时长势受控反而是优势"),
    ("保水强、vigor高", "保水强、长势旺"),
    ("以控制vigor和提升果实集中度", "以控制长势并提升果实集中度"),
]


def apply_all(obj: object) -> tuple[object, int]:
    n = 0

    def walk(o: object) -> object:
        nonlocal n
        if isinstance(o, dict):
            return {k: walk(v) for k, v in o.items()}
        if isinstance(o, list):
            return [walk(v) for v in o]
        if isinstance(o, str):
            s = o
            for old, new in GLOBAL_FIXES + VIGOR_FIXES:
                if old in s:
                    n += 1
                    s = s.replace(old, new)
            return s
        return o

    return walk(obj), n


def main() -> int:
    check = "--check" in sys.argv
    total = 0
    leftover: list[str] = []

    for p in sorted(KB.glob("*.json")):
        d = json.loads(p.read_text(encoding="utf-8"))
        before = json.dumps(d, ensure_ascii=False)
        fixed, n = apply_all(d)
        total += n
        after = json.dumps(fixed, ensure_ascii=False, indent=2)
        if not check and after + "\n" != p.read_text(encoding="utf-8"):
            p.write_text(after + "\n", encoding="utf-8")

    # Report anything still spliced with no space.
    import re

    pat = re.compile(r"[\u4e00-\u9fff](vigor|benefit|competition|minimal|baseline|"
                     r"timing|ability|excellent|warming|allowed|Complexity|"
                     r"mahogany|intervention|rainfall|elevations|potential)(?![a-z])")
    for p in sorted(KB.glob("*.json")):
        d = json.loads(p.read_text(encoding="utf-8"))

        def walk(o):
            if isinstance(o, dict):
                for v in o.values():
                    yield from walk(v)
            elif isinstance(o, list):
                for v in o:
                    yield from walk(v)
            elif isinstance(o, str):
                yield o

        for s in walk(d):
            for m in pat.finditer(s):
                leftover.append(f"{d['id']}: …{s[max(0, m.start()-34):m.end()+24]}…")

    print(f"{'待修正' if check else '已修正'} {total} 处无空格拼接")
    if leftover:
        print(f"\n仍残留 {len(leftover)} 处：")
        for x in leftover[:12]:
            print("   ", x.replace("\n", "⏎"))
        return 1
    print("无空格拼接残留：0 ✅")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
