#!/usr/bin/env python3
"""Remove invented specificity from references and body text.

Three classes of problem found by audit:

1. 36 references were generated from a template — "[Institution] [Topic]
   Technical Manual / Best Practice Guide". The institutions are real and the
   topics match the chapter, but those exact document titles almost certainly do
   not exist. A reader who searches for them finds nothing and learns to distrust
   every other citation on the page. Rewritten as institutional attributions:
   what the body actually publishes, with the institution's own site as the link.

2. Two commercial MLF strain designations ("MStrain系列", "Cyona 787") appear in
   a process table with no source. Real strains are named by supplier catalogue
   codes; these match no known product. Replaced with the generic description the
   row was trying to convey.

3. One reference cited EU planting rights but linked to the EU pesticides
   database, and its title carried a spliced fragment ("PDO/PGI 规格书s").

Run:  python3 scripts/reference_hygiene.py          # apply
      python3 scripts/reference_hygiene.py --check  # report only
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KB = ROOT / "data" / "seed" / "knowledge"

# Template-generated titles -> honest institutional attribution.
# The pattern is "<institution> <topic> <generic document noun>"; we keep the
# institution and the topic, drop the invented document name.
REWRITE_TITLES: dict[str, str] = {
    "Viticulture Guidelines": "葡萄栽培公开技术资料",
    "Vineyard Density and Training Systems Technical Manual": "种植密度与架式系统公开资料",
    "Phylloxera Resistance Monitoring and Management Strategies": "抗根瘤蚜监测与管理公开资料",
    "Sustainable Vitiviniculture Guidelines: Canopy Management Module": "可持续葡萄栽培公开指引（冠层管理部分）",
    "Vineyard Water Management Decision Support Tools": "葡萄园水分管理公开资料",
    "Sustainable Viticulture Guidelines: Soil Management Module": "可持续葡萄栽培公开指引（土壤管理部分）",
    "Vineyard Soil Health Assessment Protocols": "葡萄园土壤健康评估公开资料",
    "Climate, Terroir and Vit-zones: Guidelines for Zoning": "气候、风土与种植分区指引",
    "Sustainable Vitiviniculture Guidelines: Climate Resilience Module": "可持续葡萄栽培公开指引（气候韧性部分）",
    "Harvest Decision Support Tools and Protocols": "采收决策支持公开资料",
    "Ripening Monitoring Guidelines for Varieties": "品种成熟度监测公开指引",
    "Fermentation Temperature Management Technical Guide": "发酵温度管理公开资料",
    "Nitrogen Nutrition for Grapes and Wine: Best Practice Manual": "葡萄与葡萄酒氮营养公开资料",
    "Cap Management and Extraction Efficiency Technical Guide": "酒帽管理与萃取效率公开资料",
    "Tannin Extraction and Management in Red Varieties: Best Practice Manual": "红品种单宁萃取与管理公开资料",
    "Pressing Fractions and Clarification Efficiency Technical Guide": "压榨分级与澄清效率公开资料",
    "Aroma Preservation in Cool Climate Whites: Best Practice Manual": "凉爽气候白葡萄酒香气保留公开资料",
    "OIV International Code of Oenological Practices: Malolactic Fermentation Guidelines":
        "国际酿酒法规汇编（苹果酸-乳酸发酵部分）",
    "MLF Monitoring and Control Technical Manual": "MLF 监测与控制公开资料",
    "Bacterial Spoilage Prevention in White Wines: Best Practice Guide": "白葡萄酒细菌性腐败防控公开资料",
    "OIV International Code of Oenological Practices: Oak Products Usage Guidelines":
        "国际酿酒法规汇编（橡木制品使用部分）",
    "Micro-oxygenation in Wine Aging Technical Manual": "陈酿微氧化公开资料",
    "Oak Flavor Extraction and Management Best Practice Guide": "橡木风味萃取与管理公开资料",
    "OIV International Code of Oenological Practices: Sparkling Wine Production Methods":
        "国际酿酒法规汇编（起泡酒生产方法部分）",
    "Traditional vs Tank Method Technical Comparison Manual": "传统法与罐式法对比公开资料",
    "Sparkling Wine Quality Attributes and Process Control Guide": "起泡酒品质属性与过程控制公开资料",
    "OIV International Code of Oenological Practices: Sweet Wine Production Methods":
        "国际酿酒法规汇编（甜型葡萄酒生产方法部分）",
    "Botrytis Cinerea Management and Ice Wine Protocols Technical Manual": "贵腐管理与冰酒工艺公开资料",
    "Appassimento Techniques for Concentrated Flavors Best Practice Guide": "风干浓缩工艺公开资料",
    "OIV International Code of Oenological Practices: Traditional Winemaking Techniques":
        "国际酿酒法规汇编（传统酿造技术部分）",
    "Orange Wine and Flor Aging Technical Manuals": "橙酒与 Flor 陈年公开资料",
    "Carbonic Maceration Best Practice Guide for Cool Climate Reds": "二氧化碳浸渍工艺公开资料",
    "OIV International Code of Oenological Practices: Lees Management Guidelines":
        "国际酿酒法规汇编（酒泥管理部分）",
    "Sur Lie Aging Technical Manual and H₂S Prevention Protocols": "酒泥陈酿与硫化氢防控公开资料",
    "Yeast Mannoproteins Functionality in White Wines Best Practice Guide": "酵母甘露蛋白功能公开资料",
    "OIV International Code of Oenological Practices: Fining and Filtration Guidelines":
        "国际酿酒法规汇编（下胶与过滤部分）",
    "Cold Stabilization Energy Efficiency Technical Manual": "冷稳定化能耗公开资料",
    "Membrane Fouling Prevention in Wine Filtration Best Practice Guide": "膜污染防控公开资料",
    "OIV International Code of Oenological Practices: Sanitation and Disinfection Guidelines":
        "国际酿酒法规汇编（清洁与消毒部分）",
    "Biofilm Prevention in Wine Facilities Technical Manual": "酒厂生物膜防控公开资料",
    "Brettanomyces Management Strategies for Premium Wine Production Best Practice Guide":
        "Brettanomyces 管理策略公开资料",
}

# Body-text fixes. Each removes an invented or spliced fragment.
BODY_FIXES: list[tuple[str, str]] = [
    # Invented commercial strain designations in a process table.
    ("本土驯化菌株或MStrain系列", "本土驯化菌株或商业混合菌株"),
    ("特定商业菌株（如Cyona 787）", "产双乙酰活性高的商业菌株"),
    # English spliced into Chinese clauses.
    ("钠dispersion破坏结构", "钠离子分散破坏结构"),
    ("半分解有机物（ humus前体）", "半分解有机物（腐殖质前体）"),
    ("|  excellent排水+空气流通 |", "| 排水与空气流通良好 |"),
    ("** warming趋势的正面效应**", "**变暖趋势的正面效应**"),
    ("reservoirs建设+滴灌效率提升", "水库建设 + 滴灌效率提升"),
    (": rotten egg smell提示H₂S存在", "：臭鸡蛋气味提示 H₂S 存在"),
    ("❌  minimal contact甚至完全分离", "❌ 极少酒泥接触甚至完全分离"),
    ("先MLF后入桶 or 桶内轻度bâtonnage促进整合", "先完成 MLF 再入桶，或桶内轻度搅拌促进整合"),
    ("Heavy烘烤时浓度峰值", "重度烘烤时浓度峰值"),
    ("所有烘烤等级均有，Heavy最高", "所有烘烤等级均有，重度最高"),
    ("1-2°C/hour避免玻璃破裂", "1-2 °C/小时，避免玻璃破裂"),
    (":  glycol夹套：适合大型罐", "：乙二醇夹套：适合大型罐"),
    ("**03 Winemaking模块**", "**03 酿造模块**"),
    (": yeast aroma", "：酵母香气"),
    ("Yeast extracts或专用MLF nutrients", "酵母提取物或专用 MLF 营养剂"),
    ("（如Dimethyl dicarbonate，法规允许范围内）", "（如二甲基碳酸盐，法规允许范围内）"),
    ("Sorbic acid/potassium sorbate组合", "山梨酸 / 山梨酸钾组合"),
    (" catechin/epicatechin低聚物至聚合物", "儿茶素 / 表儿茶素低聚物至聚合物"),
    ("超过2 cc/L/year时", "透氧率超过 2 cc/L/年时"),
    ("**Press wine末段**", "**压榨酒末段**"),
    ("Cuvée/Prestige/Cuve分层模型", "Cuvée / 首榨 / 压榨酒 分层模型"),
    ("**Prestige段**", "**中间榨段**"),
    # Spliced fragment + wrong link target.
    ("Common Market Organisation: wine planting rights and PDO/PGI 规格书s",
     "共同市场组织：葡萄酒种植权与 PDO/PGI 制度"),
    # The body carries its own copy of the reference list (stripped at render
    # time, but wrong in the source either way).
    ("Common Market Organisation: wine planting rights, PDO/PGI 规格书s (regulatory texts, per-vintage updates).",
     "Commission of the European Union — 共同市场组织：葡萄酒种植权与 PDO/PGI 制度（法规文本，逐年更新）。"),
    # The references[] array holds its own copy of the same title.
    ("Common Market Organisation: wine planting rights and PDO/PGI 规格书s",
     "共同市场组织：葡萄酒种植权与 PDO/PGI 制度"),

    # --- structured fields, not just body ---
    # scientific_principles / key_concepts / data_points carry the same splices.
    ("Heavy烘烤（200°C/60min）释放的愈创木酚浓度是Light烘烤的3-5倍",
     "重度烘烤（200 °C/60 分钟）释放的愈创木酚浓度是中度烘烤的 3-5 倍"),
    ("法国橡木透氧率0.8-1.2 cc/L/year vs 美国橡木1.5-2.5 cc/L/year，差异达2倍",
     "法国橡木透氧率 0.8-1.2 cc/L/年，美国橡木 1.5-2.5 cc/L/年，相差约一倍"),
    ("超过2 cc/L/year透氧率时萜烯类保留率下降约25-40%，香气衰退风险显著",
     "透氧率超过 2 cc/L/年时，萜烯类保留率下降约 25-40%，香气衰退风险显著"),
    (">2 cc/L/year时萜烯类保留率下降25-40%",
     "透氧率高于 2 cc/L/年时萜烯类保留率下降 25-40%"),
    ("嗅觉阈值为 rotten egg smell，>0.5mg/L需紧急干预",
     "嗅觉特征为臭鸡蛋气味，高于 0.5 mg/L 需紧急干预"),
    ("Dimethyl dicarbonate (DMDC)", "二甲基碳酸盐（DMDC）"),
]

# The EU reference pointed at a pesticides database; the subject is planting
# rights and GI protection, which lives elsewhere. Point at the Commission's
# agriculture domain rather than keep a mismatched deep link.
URL_FIXES: dict[str, str] = {
    "https://food.ec.europa.eu/plants/pesticides/eu-pesticides-database_en":
        "https://agriculture.ec.europa.eu/",
}


def apply_fixes(obj: object) -> tuple[object, int]:
    """Apply BODY_FIXES recursively; return the rewritten value and a count.

    Strings are immutable, so this must return the new value rather than mutate
    in place. An earlier version counted fixes and wrote nothing back — it
    reported 8 changes across 0 files. Unit symbols like cc/L/year are correct
    as written and are deliberately not in the fix list.
    """
    n = 0
    if isinstance(obj, dict):
        out = {}
        for k, v in obj.items():
            out[k], c = apply_fixes(v)
            n += c
        return out, n
    if isinstance(obj, list):
        out = []
        for v in obj:
            nv, c = apply_fixes(v)
            out.append(nv)
            n += c
        return out, n
    if isinstance(obj, str):
        for old, new in BODY_FIXES:
            if old in obj:
                n += 1
                obj = obj.replace(old, new)
        return obj, n
    return obj, 0


def main() -> int:
    check = "--check" in sys.argv
    changed_files = 0
    stats = {"title": 0, "body": 0, "url": 0}

    for p in sorted(KB.glob("*.json")):
        d = json.loads(p.read_text(encoding="utf-8"))
        before = json.dumps(d, ensure_ascii=False)

        for r in d.get("references") or []:
            t = r.get("title") or ""
            if t in REWRITE_TITLES:
                stats["title"] += 1
                if not check:
                    r["title"] = REWRITE_TITLES[t]
            u = r.get("url")
            if u in URL_FIXES:
                stats["url"] += 1
                if not check:
                    r["url"] = URL_FIXES[u]

        fixed, n = apply_fixes(d)
        stats["body"] += n
        if not check:
            d = fixed

        after = json.dumps(d, ensure_ascii=False, indent=2)
        if after != before:
            changed_files += 1
            if not check:
                p.write_text(after + "\n", encoding="utf-8")

    # Report anything still template-shaped.
    leftover = []
    for p in sorted(KB.glob("*.json")):
        d = json.loads(p.read_text(encoding="utf-8"))
        for r in d.get("references") or []:
            t = r.get("title") or ""
            if re.search(r"(Technical Manual|Best Practice|Technical Guide|Protocols)$", t):
                leftover.append(f"{d['id']}: {t}")

    if check:
        print(f"--check：标题待改 {stats['title']}，正文待改 {stats['body']}，链接待改 {stats['url']}")
    else:
        print(f"改写引用标题 {stats['title']} 条，正文修正 {stats['body']} 处，链接修正 {stats['url']} 处")
        print(f"涉及 {changed_files} 个文件")

    if leftover:
        print(f"\n仍为模板式标题 {len(leftover)} 条：")
        for x in leftover:
            print("   ", x)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())