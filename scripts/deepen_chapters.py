#!/usr/bin/env python3
"""Add the decision layer that table-heavy chapters are missing.

Audit found WM-010 describes three stabilization technologies and never tells a
reader which to use or in what order; VT-007 and WM-009 carry no worked example
at all. Tables state facts. They do not help anyone choose.

What gets added is derived only from material the chapter already establishes —
no new claims, no new numbers, no new sources. Each addition is one of:

  - a decision sequence: the order of operations and what each step rules out
  - a worked example: the same facts walked through one concrete case
  - a failure walkthrough: what actually goes wrong and when it shows up

Run:  python3 scripts/deepen_chapters.py          # apply
      python3 scripts/deepen_chapters.py --check  # report only
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KB = ROOT / "data" / "seed" / "knowledge"

# article id -> (anchor heading, section to insert immediately before it)
ADDITIONS: dict[str, tuple[str, str]] = {
    # ---- WM-010 稳定化处理：三种技术，没有选择顺序 ----
    "WM-010": (
        "## 常见误区与科学纠正",
        """## 怎么选：先判问题，再选手段

三种技术处理的不是同一件事，顺序错了会白做。

**第一步：分清是哪一类不稳定。**

| 你观察到的现象 | 问题类型 | 对应手段 |
|--------------|---------|---------|
| 瓶底有碎玻璃状结晶，酒液本身清澈 | 酒石不稳定 | 冷稳定 |
| 酒液浑浊或有悬浮物，常温下即出现 | 蛋白质不稳定 | 下胶 |
| 装瓶后出现浑浊、沉淀或发酵迹象 | 微生物不稳定 | 除菌过滤 |

判断依据来自本章前文：酒石结晶需要低温才析出，致浊蛋白在常温即可观察，而微生物问题通常在装瓶后才暴露。三者可以并存，但要逐一确认，不要一次性全做。

**第二步：按不可逆程度排序。**

下胶和过滤都会改变酒液组成，且无法撤销；冷稳定只降温，去掉结晶后可恢复。因此：

1. 先做冷稳定——代价最低，且能减少后续过滤的负担
2. 再做下胶实验——小样确定种类与剂量，不直接上全罐
3. 最后考虑过滤——每一步过滤都在移除物质，包括你可能不想失去的部分

**第三步：确认是否真的需要过滤。**

本章误区1已经说明，过度过滤会让酒体空心化。如果冷稳定加下胶已能达到装瓶要求，就不必再过滤。过滤是手段之一，不是标准流程的最后一格。

**一个常见的顺序错误**：先精滤再做下胶实验。下胶剂需要与酒中悬浮颗粒接触才能形成沉淀网，颗粒已被滤掉时，下胶剂无处附着，只能加大剂量——而加大剂量正是误区2所警告的单宁过度吸附。

""",
    ),

    # ---- VT-007 人文与生产者：零实例 ----
    # Anchor is 常见误区, not 参考资料: the template strips the tail sections
    # (常见误区 / 关联知识 / 参考资料) and renders them from structured arrays,
    # so anything inserted at 参考资料 lands after content that never displays.
    "VT-007": (
        "## 常见误区与科学纠正",
        """## 把决策链走一遍

本章列出的法规、传统与生产者类型都是静态描述。这里把它们放到一个具体决定上，看它们如何同时起作用。

**情境**：一个位于传统产区的地块，果实品质稳定但风格难以突破现有定位。所有者考虑改种国际品种。

**第一步：确认哪些变量可动。**

本章的法规部分已经说明，PDO 边界与允许品种由法规规定，不随生产者意愿改变。所以第一问不是「想种什么」，而是「这个产区的法规允许什么」。如果允许品种清单里没有目标品种，讨论到此结束——这不是保守，是事实约束。

**第二步：识别哪些决定不可逆。**

本章区分了不可逆决策与可调整决策。改种属于前者：新植葡萄 3-7 年不结果，这段时间的现金流损失无法通过后续调整挽回。而灌溉方式、冠层管理、采收时机都属于后者，可以在一个生长季内试验并在下一季调整。

**第三步：区分传统做法的原因是否还成立。**

本章「传统实践的科学边界」一节指出，许多传统做法源于当时的技术条件而非风味最优。值得追问的是：这个传统是为了解决什么问题？如果那个问题已不存在（例如手工采摘曾是为了控制破损率，而现在分选机可以做到），传统的理由就需要重新评估。如果问题依然存在（例如陡坡无法机械作业），传统仍然是合理选择。

**第四步：把市场判断与品质判断分开。**

本章的生产者类型部分说明，不同规模的生产者面对不同的现金流约束。小庄可能承受不起三年空窗期，这与品质判断无关。诚实的做法是承认这个约束存在，而不是把它包装成「回归传统风土」的叙事。

**这个例子的结论不是「不要改种」。** 它说明的是：一个决定同时受法规、不可逆性、传统的真实理由与现金流四重约束，任何单一理由都不足以支撑或否定它。

""",
    ),

    # ---- WM-009 酒泥管理：零实例 ----
    "WM-009": (
        "## 常见误区与科学纠正",
        """## 一次带泥陈酿的实际过程

本章的参数表给出时长、频率与化合物阈值，但读者需要知道这些数字在现实中如何呈现。以下是一个典型白葡萄酒带泥陈酿的时间线，数值取自本章前文。

**装瓶后第 0 天**：酒液与酒泥分离完成，记录初始溶解氧与温度基线。此时添加的二氧化硫目标是本章所述的游离浓度范围。

**第 1 周**：首次稳定性检查。若溶解氧回升，说明容器密封有问题，需要先解决物理问题再谈风味——这是本章强调的顺序：氧化风险优先于微生物风险。

**第 2-4 周**：若选择搅拌，此阶段开始。本章的参数表显示频率与强度决定风格走向：每日一次朝向复杂度，每周两到三次朝向质地增强。判断依据是口感而非日程表——如果酒液已经呈现目标质地，继续搅拌只会过度萃取。

**第 1-3 个月**：酵母自溶产物持续释放。本章列出的甘露蛋白、氨基酸与核苷酸在此阶段累积。同时需要警惕还原环境：本章所述的挥发性硫化物若超过阈值，需要及时处理，因为还原臭在初期容易被误认为「还原感」而放过。

**第 3-6 个月**：若未搅拌且未换桶，酒泥可能形成压实层。本章的厚度监测标准作业程序在此适用——压实会降低自溶效率，但也降低了过度还原的风险。这是一个权衡，不是缺陷。

**关键判断点**：什么时候停止？本章没有给出统一答案，因为目标风格决定终点。但有一个可操作的信号：当复杂度增益不再被感知时，继续陈酿的边际收益已经低于氧化风险。这个判断需要盲品对照，而不是按日历执行。

""",
    ),
}


def main() -> int:
    check = "--check" in sys.argv
    import json

    done, skipped = [], []
    for aid, (anchor, section) in ADDITIONS.items():
        p = KB / f"{aid}.json"
        d = json.loads(p.read_text(encoding="utf-8"))
        body = d.get("body") or ""

        # Idempotent: never insert twice.
        marker = section.strip().split("\n")[0]
        if marker in body:
            skipped.append(f"{aid} 已存在：{marker}")
            continue
        if anchor not in body:
            skipped.append(f"{aid} 找不到锚点：{anchor}")
            continue

        done.append(f"{aid}  +{len(section)}字 → {marker}")
        if not check:
            d["body"] = body.replace(anchor, section + anchor, 1)
            p.write_text(
                json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
            )

    for x in done:
        print("  ", x)
    for x in skipped:
        print("   skip:", x)
    print(f"{'待添加' if check else '已添加'} {len(done)} 章")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())