#!/usr/bin/env python3
"""Patch region/country masterclass blocks from the 2026-12 BetterWine/Life intake.

Merges (does not overwrite) `attributes.masterclass` on:
  - region-douro        (Porto & Douro Wines EN tutorial)
  - country-portugal    (WOP Brochure EN/ZH + Porto tutorial)
  - country-greece      (希腊大师班-北京 masterclass)

Human-readable draft: docs/data-governance/region-masterclass-patches-2026-12.md
Run: python3 scripts/patch_region_masterclasses.py
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SEED = ROOT / "data" / "seed"

TODAY = "2026-12-18T00:00:00Z"

DOURO_MC = {
    "source": "用户提供《Porto & Douro Wines EN》（Porto Tutorials 教育材料，时点口径）",
    "stats": [
        {"label": "划定产区总面积", "value": "250,000 公顷", "qualifier": "教程口径；葡萄园 43,655 公顷（17.5%）"},
        {"label": "Baixo Corgo", "value": "45,000 ha / 葡萄园 13,439 ha（29.9%）", "qualifier": "教程子产区表"},
        {"label": "Cima Corgo", "value": "95,000 ha / 葡萄园 20,314 ha（21.4%）", "qualifier": "教程子产区表"},
        {"label": "Douro Superior", "value": "110,000 ha / 葡萄园 9,902 ha（9.0%）", "qualifier": "教程子产区表"},
        {"label": "年降雨梯度", "value": "1,200 mm（Baixo Corgo）→ 380 mm（Douro Superior）", "qualifier": "教程气候段"},
        {"label": "可产波特葡萄园", "value": "约 32,000 / 44,000 公顷", "qualifier": "教程地块分级段口径"},
    ],
    "soils": [
        {"zone": "片岩（schist）", "text": "质地多样、透水透气、吸热强；有机质低的贫瘠土壤，利于成熟（教程）"},
    ],
    "history_points": [
        "1678 首批波特输英；1703 Methuen 条约深化英葡贸易（教程年表）",
        "1756 Companhia Geral da Agricultura das Vinhas do Alto Douro 成立——世界首个划定与监管葡萄酒产区（教程口径；WOP 中文册称 1754，两说并存）",
        "1863 根瘤蚜入侵后嫁接重建（教程）",
        "1933 波特酒研究所成立；1947 地块质量分级制度（Moreira da Fonseca 法，A–F 六级）",
        "1978 杜罗首瓶酒庄年份波特；2001 Alto Douro 葡萄园文化景观列入 UNESCO 世界遗产",
        "2003 IVDP（波特与杜罗葡萄酒研究所）成立，负责质检、认证与推广",
    ],
    "quality_control": "地块分级 12 项要素打分（位置/海拔/坡度/基岩/土壤/朝向/遮蔽/产量/品种/密度/整形/树龄），A 级 >1200 分至 F 级 201–400 分；波特酒庄须维持 ≥150,000 L 常备库存且只售出库存三分之一（自产装瓶豁免）——教程口径",
    "grapes_note": "法定品种 exclusively indigenous：白 Malvasia Fina、Códega de Larinho、Rabigato、Gouveio、Viosinho、Moscatel Galego Branco；红 Touriga Nacional、Tinta Roriz、Tinta Amarela、Sousão、Tinta Barroca、Tinto Cão、Touriga Franca（教程）",
    "styles_note": "波特风格：Ruby（Reserve/LBV/Vintage）、Tawny（10/20/30/40 年指示与 Colheita ≥7 年桶陈）、White、Rosé；传统木槽踩葡萄与 Barcos Rabelos 平底船运输至 Gaia 酒窖（教程）",
}

PORTUGAL_MC = {
    "source": "用户提供《WOP_Brochure_English / WOP_Brochure_Simp Chinese》（葡萄牙葡萄酒官方推广册）+《Porto & Douro Wines EN》",
    "stats": [
        {"label": "本土葡萄品种", "value": "250+ 种", "qualifier": "brochure 口径；仅少数走出国门"},
        {"label": "法定产区（地图）", "value": "28 个 DOC", "qualifier": "brochure 地图口径；Douro/Porto、Madeira/Madeirense、Setúbal/Palmela 三组地理重合"},
    ],
    "history_points": [
        "世界首个划定葡萄酒产区的年份两说并存：EN 教程称 1756（Companhia Geral），ZH brochure 称 1754——均标注，不裁定",
        "葡萄酒革命：世界银行支持杜罗河谷规划重组并推广至其他产区；1990 年代 EU 补贴推动葡萄园与酒厂大规模投资，私人酒庄自酿自装趋势形成（brochure）",
        "Távora-Varosa 1989 年成为葡萄牙首个起泡酒划定产区；老藤约半数为 Malvasia Fina，亦广泛种植 Chardonnay/Pinot Noir（brochure）",
        "Vinho Verde 的 Pedernã 即 Alvarinho，天然高酸利于起泡（brochure）",
    ],
    "quality_control": "DOC（Denominação de Origem Controlada/Protegida）与 IGP 两级体系；DOURO/PORTO 等产区受 IVDP 监管（brochure + 教程）",
}

GREECE_MC = {
    "source": "用户提供《希腊大师班-北京》（希腊葡萄酒官方认证讲师吴敏演示，北京）",
    "stats": [
        {"label": "最早种植证据", "value": "约 6,500 年前压碎葡萄", "qualifier": "腓立比地区发现（演示口径）"},
        {"label": "圣托里尼葡萄园", "value": "全岛仅约 1,400 公顷", "qualifier": "演示口径；50 年以上老藤、品种超 90 个"},
        {"label": "甜酒法规产区", "value": "OPE 8 个（麝香/黑月桂）", "qualifier": "演示分级表；OPAP 25 个 PDO 多为干型"},
        {"label": "Samos 甜酒法规", "value": "1934 年成立", "qualifier": "19 世纪中期萨摩斯麝香已走俏欧洲（演示）"},
    ],
    "soils": [
        {"zone": "圣托里尼", "text": "约公元前 1627 年火山爆发覆盖黑色火山岩；火山岩储热反射热量，根系深入取水，赋予矿物感（演示）"},
    ],
    "history_points": [
        "青铜时代初期圣托里尼已开始酿酒，逾 4,000 年历史（演示）",
        "Assyrtiko：高酸、低芳香、纯净；中-满酒体高酒精度；常与 Sauvignon Blanc、Malagousia、Aidani、Athiri、Roditis 混酿（演示）",
        "Agiorgitiko：国际知名度最高的希腊本土红；中-高酸中单宁色深；PDO Nemea 按海拔 230/450/650/900 分子区（演示）",
        "Xinomavro：「希腊的内比奥罗」，高酸高单宁强陈年；PDO Naoussa 为最佳种植区（演示）",
        "Tsipouro：葡萄渣+酵母发酵蒸馏的果渣烈酒，PGI Tyrnavos 为重镇，多次蒸馏风味纯净（演示）",
    ],
    "quality_control": "分级术语：Reserve（白 ≥1 年陈/红 ≥2 年陈）、Grande Reserve、特级珍藏（红 ≥4 年上市前陈酿）等（演示口径）；篮状（goblet）整枝为圣托里尼强风适应（通则）",
}

PATCHES = {
    "region-douro": DOURO_MC,
    "country-portugal": PORTUGAL_MC,
    "country-greece": GREECE_MC,
}


def main() -> int:
    # Group entities by file so each file is loaded, mutated and written exactly once.
    by_file: dict[Path, list[str]] = {}
    entity_index: dict[str, tuple[Path, dict]] = {}
    for path in sorted(SEED.glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        for ent in data.get("entities", []):
            eid = ent.get("id")
            if eid in PATCHES:
                by_file.setdefault(path, []).append(eid)
                entity_index[eid] = (path, ent)

    missing = set(PATCHES) - set(entity_index)
    if missing:
        raise SystemExit(f"entity not found: {sorted(missing)}")

    for path, eids in by_file.items():
        data = json.loads(path.read_text(encoding="utf-8"))
        for ent in data.get("entities", []):
            eid = ent.get("id")
            if eid not in PATCHES:
                continue
            mc = PATCHES[eid]
            attrs = ent.setdefault("attributes", {})
            existing = attrs.get("masterclass") or {}
            # Merge: keep any previously published fields; overwrite source with the new intake.
            merged = {**existing}
            for key, value in mc.items():
                if key == "source":
                    merged["source"] = value
                elif isinstance(value, list) and isinstance(merged.get(key), list):
                    seen = {json.dumps(x, ensure_ascii=False, sort_keys=True) for x in merged[key]}
                    for item in value:
                        k = json.dumps(item, ensure_ascii=False, sort_keys=True)
                        if k not in seen:
                            merged[key].append(item)
                            seen.add(k)
                else:
                    merged[key] = value
            attrs["masterclass"] = merged
            ent["updated_at"] = TODAY
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        for eid in eids:
            print(f"patched {eid} -> {path.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
