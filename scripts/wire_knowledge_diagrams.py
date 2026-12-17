#!/usr/bin/env python3
"""Wire completed SVG diagrams into their knowledge articles.

The three original SVGs existed on disk but were referenced by no page, and the
article `diagrams` arrays still said `planned`. This script binds each finished
diagram to the article it actually illustrates and flips its status.

Usage:
    python3 scripts/wire_knowledge_diagrams.py            # dry-run report
    python3 scripts/wire_knowledge_diagrams.py --apply    # write changes
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KDIR = ROOT / "data" / "seed" / "knowledge"
PUBLIC = ROOT / "apps" / "site" / "public"

# article id -> diagrams it genuinely illustrates.
# VT-004 is the climate article, so it gets the climate-hierarchy diagram;
# the terroir four-dimension model belongs to VT-012 (case synthesis).
ASSIGNMENTS: dict[str, list[dict]] = {
    "VT-001": [
        {
            "id": "DIAG-VT-001",
            "title_zh": "葡萄藤解剖结构图",
            "title_en": "Grapevine Anatomy",
            "src": "/images/knowledge/vt-001-grapevine-anatomy.svg",
            "alt": "葡萄藤结构示意图，标注主干、结果母枝、叶片、果穗与根系，底部附八阶段物候周期条",
            "caption": "营养器官与生殖器官的位置关系；物候顺序为休眠→萌芽→展叶→开花→坐果→转色→成熟→采收。",
            "status": "completed",
        }
    ],
    "VT-004": [
        {
            "id": "DIAG-VT-005",
            "title_zh": "气候层级关系图",
            "title_en": "Climate Hierarchy",
            "src": "/images/knowledge/vt-005-climate-hierarchy.svg",
            "alt": "三层嵌套结构图，自上而下为宏观气候、中观气候与微观气候，各层列出关键参数与尺度对比",
            "caption": "宏观气候决定品种可行性边界；中观气候经坡向、海拔、水体调制；微观气候是栽培可直接干预的层级。",
            "status": "completed",
        }
    ],
    "VT-012": [
        {
            "id": "DIAG-VT-004",
            "title_zh": "风土四维模型图",
            "title_en": "Terroir Four-Dimension Model",
            "src": "/images/knowledge/vt-004-terroir-four-dimension.svg",
            "alt": "四个圆形节点分别代表气候、土壤、地形与人文管理，围绕中心的风土节点以虚线相连并标注交互关系",
            "caption": "风土不是单一因素决定论；四维度通过微气候调节、霜冻保护、根系适配与管理可行性相互作用。",
            "status": "completed",
        }
    ],
}


def main() -> int:
    apply = "--apply" in sys.argv
    updated = 0

    for aid, diagrams in ASSIGNMENTS.items():
        path = KDIR / f"{aid}.json"
        if not path.exists():
            print(f"  skip {aid}: article file missing")
            continue

        # Verify every asset actually exists before claiming it is completed.
        for d in diagrams:
            rel = d["src"].lstrip("/")
            if not (PUBLIC / rel).exists():
                print(f"  ERROR {aid}: asset missing on disk -> {d['src']}")
                return 1

        article = json.loads(path.read_text(encoding="utf-8"))
        before = article.get("diagrams") or []
        article["diagrams"] = diagrams
        if apply:
            path.write_text(
                json.dumps(article, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
        updated += 1
        print(f"  {aid}: {len(before)} planned -> {len(diagrams)} completed")

    if apply:
        print(f"\nWrote diagrams into {updated} articles.")
    else:
        print("\nDry-run only. Re-run with --apply to write.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())