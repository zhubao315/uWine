#!/usr/bin/env python3
"""Fold the Sicily masterclass deck into the region-sicily entity.

Adds attributes.masterclass (stats/soils/history paraphrased from the deck,
all figures labelled with their vintage) and attributes.gallery
(extracted deck photography). Run once; idempotent.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / "data" / "seed" / "regions.json"

MASTERCLASS = {
    "source": "用户提供《西西里大师班ppt 北京》（Wines of Sicilia DOC 教育演示，数据时点 2017–2019）",
    "stats": [
        {"label": "Sicilia DOC 酒庄", "value": "400+", "qualifier": "2019 年 5 月演示口径"},
        {"label": "葡萄种植者", "value": "7,563", "qualifier": "2019 年 5 月演示口径"},
        {"label": "Sicilia DOC 葡萄园面积", "value": "20,745 公顷", "qualifier": "2019 年 4 月演示口径"},
        {"label": "DOC 认证装瓶量", "value": "约 8,050 万瓶（2018）/ 预计 1 亿瓶（2019）", "qualifier": "演示材料预测值，现行数字待 Consorzio 复核"},
        {"label": "岛屿面积", "value": "25,700 平方公里", "qualifier": "演示材料（意大利面积最大大区）"},
        {"label": "法定产区数（时点口径）", "value": "1 DOCG + 23 DOC", "qualifier": "2019 演示口径，现行名录待复核"},
        {"label": "认证葡萄品种", "value": "52 种", "qualifier": "演示材料 slide 11"},
        {"label": "有机葡萄园占比", "value": "约 37–38%（占全国有机葡萄园）", "qualifier": "引 ISMEA–SINAB 2017，材料内两页数字并存"},
    ],
    "soils": [
        {"zone": "东北角", "text": "侵入火成岩与变质岩，陡坡含山谷"},
        {"zone": "西西里北部", "text": "第三纪石灰岩与沉积丘陵，含冲积与沿海平原，富氧化铁与黏土"},
        {"zone": "西西里西部", "text": "石灰岩、黏土、红土与沙土混杂；第三纪黏土复理石、石灰岩、砂岩与石膏丘陵及沿海平原"},
        {"zone": "内陆近马多尼山脉", "text": "高山混合组成，黏土与轻度钙化"},
        {"zone": "东南部", "text": "石灰岩与火成岩山丘"},
    ],
    "history_points": [
        "腓尼基人带来葡萄藤（岛上此前已有野生藤）；希腊殖民（公元前 8 世纪）使栽培技术普及并见于荷马史诗相关记载（演示材料 slide16）",
        "罗马帝国时期西西里葡萄酒获迅速认可；其后依次受拜占庭、穆斯林、诺曼、阿拉贡与西班牙文化影响交替发展（slide17）",
        "拿破仑时期的英国舰队与商人 Woodhouse 推动了马萨拉酒贸易兴起（slide17）",
        "约 1880 年根瘤蚜危机中西西里酿酒业得以存续，后以新生产模式研究确立 leading 产区地位（slide17，个别年份表述待核）",
    ],
    "quality_control": "认证-控制-化学分析由 IR.VO.S.（西西里葡萄酒与食用油科学院）执行，ICQRF（国家反欺诈机构）行业互检（演示材料 slide9）",
}

GALLERY = [
    {"src": "/assets/sicily-masterclass/slide1-0-image3.jpg", "caption": "西西里葡萄园风貌（大师班演示素材，封面页）"},
    {"src": "/assets/sicily-masterclass/slide10-0-image14.jpg", "caption": "地中海最大岛屿西西里（演示素材）"},
    {"src": "/assets/sicily-masterclass/slide18-0-image23.jpg", "caption": "黑珍珠（Nero d'Avola）主题页影像（演示素材）"},
    {"src": "/assets/sicily-masterclass/slide3-0-image7.jpg", "caption": "庄园/葡萄园影像（演示素材，Sicilia DOC 页）"},
]


def main() -> int:
    data = json.loads(TARGET.read_text(encoding="utf-8"))
    for ent in data["entities"]:
        if ent["id"] == "region-sicily":
            attrs = ent.setdefault("attributes", {})
            attrs["masterclass"] = MASTERCLASS
            attrs["gallery"] = GALLERY
            TARGET.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            print("patched region-sicily with masterclass + gallery")
            return 0
    raise SystemExit("region-sicily not found")


if __name__ == "__main__":
    raise SystemExit(main())
