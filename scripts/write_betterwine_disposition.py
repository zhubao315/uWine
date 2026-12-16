#!/usr/bin/env python3
"""Write docs/qa/betterwine-disposition.json: per-file disposition for all
56 files under /data/BetterWine. Prices, spirits and personal-contact
material are registered here ONLY (never published on the site).
Run: python3 scripts/write_betterwine_disposition.py
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INV = ROOT / "docs" / "qa" / "betterwine-inventory.json"
OUT = ROOT / "docs" / "qa" / "betterwine-disposition.json"

# file -> (disposition, location, reason)
M = {
    "2019葡萄酒报价（经销商）李晶.pdf": ("excluded-price", None, "经销商报价单：价格信息不411上站（治理规则），仅登记"),
    "NOVAVINO诺瓦维诺经销价v7.12.pdf": ("excluded-price", None, "经销价目：同上"),
    "价格.pdf": ("excluded-price", None, "价格单：同上"),
    "价格表到20211231.pdf": ("excluded-price", None, "价格表：同上"),
    "德国/2025年郑州腾安葡萄酒经销商价格单 宋尧-德国葡萄酒..pdf": ("excluded-price", None, "经销商价格单：同上（同批德国酒单页的酒款技术信息已单独建档）"),
    "美国精度酒庄产品报价表.pdf": ("excluded-price", "registered-only", "报价表：价格剔除；酒庄名录未取得可核技术页，本轮不建实体"),
    "贝斯隆奶酪报价单最新2023年4月19日.pdf": ("excluded-offtopic", None, "奶酪报价：非葡萄酒内容"),
    "李晶 20211115.jpg": ("excluded-price", None, "北京圣焱恒达意大利酒价格表图片：价格与泛译商品名，不411上站"),
    "玛鲁西亚精品威士忌课程.pptx": ("excluded-spirits", None, "威士忌课程：烈酒内容，葡萄酒站不收"),
    "2021 - MASTERCLASS_compressed.pdf": ("excluded-spirits", None, "Mezan Rum 朗姆酒大师课：烈酒内容"),
    "SHEET_AWARDS.pdf": ("excluded-spirits", None, "朗姆酒获奖单（Jamaica XO 等）：烈酒内容"),
    "格拉斯哥（Glasgow）酒厂及核心酒款介绍.pdf": ("excluded-spirits", None, "蒸馏酒厂介绍（扫描件）：烈酒内容，本轮未转图"),
    "南法/微信图片_20210630093958.jpg": ("excluded-privacy", None, "MÉDIVINUM 法国觅地酒庄联盟名片：含个人电话/邮箱，隐私信息不411上站"),
    "2_1_橙色庄园FEUDO ARANCIO 2022 01 wine dinner.pptx": ("done-previous-round", "winery-feudo-arancio", "已在上一轮拆解建档（R35前序）"),
    "西西里大师班ppt 北京.pptx": ("done-previous-round", "region-sicily + w6 + grapes-sicily", "已在上一轮拆解（大师班区/3产区/6品种）"),
    "西西里大师班ppt 北京.pdf": ("duplicate", "region-sicily", "同名 PPT 的 PDF 导出件，去重不重复建档"),
    "Donnafugata-资料中文.pptx": ("built", "winery-donnafugata + appellation-pantelleria + grape carricante/muscat-of-alexandria", "26页PPT拆解：五区庄园档案，酒款页为图版未逐款转录"),
    "雄鹿堡.pptx": ("built", "winery-el-coto + grape graciano", "24页PPT：历史/730ha/5款酒全档"),
    "西班牙精品葡萄酒入门讲座 杜埃罗河岸和卢埃达(1).pptx": ("built", "region-ribera-del-duero + region-rueda 补丁 + grape verdejo/graciano", "36页讲座：两区数据/土壤/历史 + 品鉴酒单（酒单仅登记于讲座页语境，不逐款建实体）"),
    "2021 阿根廷葡萄酒峰会手册(1).pdf": ("built", "region-mendoza 海拔表补丁（country无详情页）+ 10家酒庄 + grape torrontes-riojano", "16页手册：51条GI海拔 + 10酒庄页；联系人电话邮箱已剔除"),
    "里奥哈中文教材资料-whole version.pdf": ("built", "region-rioja 主题补丁", "85页教材全量提取：三子区/三类土壤/陈年分级/质量管理章节入产区页"),
    "Rioja 线上课.pdf": ("built", "region-rioja 主题补丁（DOCa年份/面积口径）", "57页线上课：与教材互证，数字标口径"),
    "贺兰山东麓产区品鉴之旅.pdf": ("built", "region-ningxia-helan 主题补丁", "17页文旅手册：列级酒庄路线名录入产区页（非官方评级）"),
    "AAVAsPoste.pdf": ("built", "region-california 主题补丁（新建加州页）", "加州AVA海报：组群结构入加州页（现行名录待TTB核）"),
    "swpbrochure2013_weblow59.pdf": ("built", "region-california 主题补丁（可持续定义）", "California Sustainable Winegrowing Program手册"),
    "TopReasonsCAWinesEco2020-WI1.pdf": ("built", "region-california 主题补丁（Certified Sustainable）", "2020生态卖点单页，与上互证"),
    "2021SeminarsTech-BJ.pdf": ("duplicate-merged", "region-california（加州历史/技术语境）", "Gus Zhu MW 加州技术讲座北京版：字体编码损坏，仅骨架可辨；与SH/GZ版为同一讲座两份拷贝，合并登记"),
    "GUSZHU讲义_SH&GZ.pdf": ("duplicate-merged", "region-california（加州历史/技术语境）", "同上同一讲座沪穗版，与北京版去重"),
    "南法/VP酒庄.pdf": ("built", "winery-val-des-pins + appellation-gres-de-montpellier + appellation-saint-drezery", "22页画册全量提取：600ha/两小产区/11款酒"),
    "法国宝豆酒庄.pdf": ("built", "winery-boudau + appellation-cotes-du-roussillon-villages", "12页扫描画册转图识别p1/p4：品牌史与Clot del Pila款，其余页待补转"),
    "加拿大威兰德酒庄.pdf": ("built", "winery-vineland + region-niagara 补丁", "21页扫描画册转图p1-2/4：1979/VQA/冰酒微气候；人物页不入图库"),
    "雾湾酒庄介绍-中文版.pdf": ("built", "winery-misty-cove", "20页扫描画册转图p1：内页实为 Misty Cove 非 Cloudy Bay，已在档案注明文件名误植"),
    "【丰德酒业】柯诺苏2019.03.pdf": ("built", "winery-cono-sur", "8页扫描画册转图p1：1993/1400ha/黑皮诺叙事"),
    "【丰德酒业】翠帝2019.03.pdf": ("registered-pending-ocr", None, "8页扫描画册未转图；Trapiche 已由峰会手册建档，此件待补转核对"),
    "北京马尔贝克日讲义.pdf": ("registered-pending-ocr", "country-argentina（待补）", "61页扫描讲义未转图；阿根廷框架已由峰会手册覆盖，讲义细节待OCR轮"),
    "如意顶汇画册.pdf": ("registered-pending-ocr", None, "10页扫描画册未转图，进口商画册待识别其酒庄构成"),
    "寻醴简介2024 -115.pdf": ("registered-network-lead", None, "SEEKVINUM寻醴进口商简介（2017创立/广甬津仓配）：无酒庄级可核事实，登记为Network线索不建实体"),
    "OTU.jpg": ("built", "winery-otu", "O:Tu销售表图片：价格列剔除，酒款/级别/产区/品种/年份/酒精度建档（20款中取10款结构化）"),
    "微信图片_20210617160341.jpg": ("built-partial", "winery-finca-abril", "Finca Abril销售单长图：取顶部2款技术页，价格剔除，下段待续转"),
    "微信图片_20210617160425.jpg": ("built-partial", "winery-eguren-ugarte", "Eguren Ugarte销售单长图：取老藤系列3款，价格剔除，下段待续转"),
    "德国/郑州腾安·葡萄酒介绍2025-3.pdf": ("registered-leads", "region-rheinhessen（线索）", "60页目录全量提取：7家德国酒庄（Erbeldinger/Turmglück/Eugen Müller/Baldauf/Hohenlohe/Karl-Haidle/Jakob Jung）仅登记线索，逐家待酒款页建档；Thörle单页另库已建"),
}


def thorle_entry(fname: str):
    return ("built", "winery-thorle + appellation-saulheim + grape scheurebe",
            "Thörle 酒款单页（15张之一）拆解入酒款档案")


def main() -> int:
    inv = json.loads(INV.read_text(encoding="utf-8"))
    rows = []
    for item in inv:
        f = item["file"]
        if "/地狱园" in f or "/城堡山园" in f or "/预言园" in f or "/村级" in f or "/酒庄级" in f or "/珍藏干型" in f or "/雷司令晚收" in f:
            disp, loc, reason = thorle_entry(f)
        elif f in M:
            disp, loc, reason = M[f]
        else:
            disp, loc, reason = ("registered-unclassified", None, "未分类残项，待人工复核")
        rows.append({
            "file": f, "bytes": item.get("bytes"), "pages": item.get("pages"),
            "inventory_category": item.get("category"),
            "disposition": disp, "site_location": loc, "reason": reason,
        })
    by_disp: dict[str, int] = {}
    for r in rows:
        by_disp[r["disposition"]] = by_disp.get(r["disposition"], 0) + 1
    OUT.write_text(json.dumps({
        "generated": "2026-12-16",
        "total_files": len(rows),
        "by_disposition": by_disp,
        "rules": ["价格/经销价只登记不上站", "烈酒/奶酪等非葡萄酒内容排除", "个人电话邮箱不411发布", "品牌自述数字一律标口径待核"],
        "files": rows,
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{OUT.relative_to(ROOT)}: {len(rows)} files, {by_disp}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
