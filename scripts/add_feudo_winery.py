#!/usr/bin/env python3
"""Append Feudo Arancio （橙色庄园） winery entity from the brand dinner deck.

Source: /data/BetterWine/2_1_橙色庄园FEUDO ARANCIO 2022 01 wine dinner.pptx
(material provided by the user; figures are the deck's self-reported
numbers and are kept status=pending with provenance notes).
Run: python3 scripts/add_feudo_winery.py
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / "data" / "seed" / "wineries.json"

ENTITY = {
    "entity_type": "winery",
    "id": "winery-feudo-arancio",
    "name": {"zh": "橙色庄园", "en": "Feudo Arancio", "aliases": ["FEUDO ARANCIO", "橙色庄园（Mezzacorona 集团）"]},
    "parent_ids": ["region-sicily"],
    "related_ids": [],
    "attributes": {
        "centroid": [12.88, 37.65],
        "centroid_source": "manual-approx (Sambuca di Sicilia)",
        "size_class": "S",
        "grapes": [
            {"zh": "红葡萄混酿（Hedonis，品种明细待核）", "en": "Red blend (Hedonis)"},
            {"zh": "芳香白葡萄混酿（Hekate）", "en": "Aromatic white blend (Hekate)"},
        ],
        "estates": {
            "sambuca_ha": 300,
            "acate_ha": 700,
            "total_ha": 1000,
            "vineyard_ha": 700,
            "soils": "Sambuca 以黏土为主，Acate 以沙土为主（演示材料）",
            "planting": "垂直篱架 VSP，4200–5000 株/公顷；8 个蓄水湖（演示材料）",
            "acquired": "2001 年获得并翻新（演示材料）",
        },
        "sustainable": {
            "certification": "据演示材料：2002 年意大利首家获 EMAS II 认证酒庄",
            "practices": ["减少化学品投入", "太阳能发电", "8 个蓄水/reservoirs", "绿色种植（演示材料表述）"],
        },
        "wines": [
            {
                "name_zh": "珍藏海东尼斯红葡萄酒",
                "name_en": "Feudo Arancio Riserva Hedonis",
                "appellation": "Sicilia DOC",
                "type": "红葡萄酒（珍藏）",
                "grapes": "红葡萄混酿（演示页未注明品种明细，待核）",
                "winemaking": "双地块手工采收：约 50% 葡萄自然风干后在法国新橡木桶陈年 18 个月，50% 鲜葡萄在不锈钢罐陈年 18 个月，苹果酸-乳酸发酵后混酿（据演示材料 slide 16–18）",
                "aroma": "红色水果、茴香、甜香料、杏仁、香草与烟草（桶陈贡献）",
                "palate": "结构深厚、单宁柔甜、多汁（演示材料译述，待品鉴档案复核）",
                "serving_temp": "16–18℃",
                "pairing": "中等脂肪红肉、陈年奶酪（演示材料）",
            },
            {
                "name_zh": "赫卡忒女神甜白葡萄酒",
                "name_en": "Feudo Arancio Hekate",
                "appellation": "Terre Siciliane IGT",
                "type": "甜白葡萄酒",
                "grapes": "芳香白葡萄混酿（品种明细演示页未注明，待核）",
                "winemaking": "葡萄日晒自然风干浓缩糖度与风味（演示材料）",
                "aroma": "干花、洋甘菊、白肉桃、杏干、蜂蜜与香料；金色琥珀色（演示材料）",
                "palate": "甜美果味，尾段一丝清新酸感（演示材料称 balsamic 余味，待核）",
                "alcohol": "12%（演示材料）",
                "serving_temp": "8–10℃",
                "pairing": "水果挞、榛子饼干、开心果甜点、西西里 cannoli、半硬奶酪与热带水果（演示材料）",
            },
        ],
        "gallery": [
            {"src": "/assets/feudo-arancio/slide6-0-image30.jpg", "caption": "橙色庄园（西西里西南海岸，品牌演示素材）"},
            {"src": "/assets/feudo-arancio/slide7-6-image40.jpg", "caption": "葡萄园风貌（品牌演示素材，PPT 第 7 页）"},
            {"src": "/assets/feudo-arancio/slide7-9-image33.jpg", "caption": "庄园影像（品牌演示素材，PPT 第 7 页）"},
            {"src": "/assets/feudo-arancio/slide16-2-image86.jpg", "caption": "Hedonis 珍藏红葡萄酒（品牌演示素材）"},
            {"src": "/assets/feudo-arancio/slide19-1-image67.jpg", "caption": "Hekate 赫卡忒甜白葡萄酒（品牌演示素材）"},
        ],
        "verification": {
            "coordinates": {"status": "unverified", "source": "manual-approx (Sambuca di Sicilia)", "evidence": None},
            "profile": {
                "status": "pending",
                "note": "品牌演示PPT《2_1_橙色庄园FEUDO ARANCIO 2022 01 wine dinner》拆解整理（2026-12-16）；面积/认证/销量等数字为演示方自述，待酒庄官方资料复核。",
            },
        },
    },
    "verification_status": "pending",
    "source_ids": ["src-wikidata"],
    "license_status": "restricted",
    "updated_at": "2026-12-16T00:00:00Z",
    "notes": "意大利 Mezzacorona 集团在西西里西南海岸的双庄园（Sambuca di Sicilia 黏土带 + Acate 沙土带）。集团销量/获奖等数字为演示材料口径（2022 wine dinner），引用须标出处与时点。",
}


def main() -> int:
    data = json.loads(TARGET.read_text(encoding="utf-8"))
    if any(e["id"] == ENTITY["id"] for e in data["entities"]):
        print("already present, skipping")
        return 0
    data["entities"].append(ENTITY)
    TARGET.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Added {ENTITY['id']} (total wineries: {len(data['entities'])})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
