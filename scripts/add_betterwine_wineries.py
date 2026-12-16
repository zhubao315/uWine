#!/usr/bin/env python3
"""Create BetterWine winery entities from decomposed brand materials.

Sources: /data/BetterWine decks & brochures (user-provided). All figures are
the materials' self-reported numbers; every entity stays status=pending.
Dealer prices and personal contact details in the sources are excluded.
Thörle wine-sheet details are parsed from the extracted sheet texts in
/tmp/betterwine-text (see scripts/inventory_betterwine.py).
Run: python3 scripts/add_betterwine_wineries.py
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / "data" / "seed" / "wineries-betterwine.json"
TXT = Path("/tmp/betterwine-text")


def seg(text: str, start: str, stops: tuple[str, ...], limit: int) -> str:
    i = text.find(start)
    if i < 0:
        return ""
    s = text[i + len(start):]
    for st in stops:
        j = s.find(st)
        if j >= 0:
            s = s[:j]
    s = re.sub(r"\s+", " ", s).strip(" ：:。")
    return s[:limit]


def thorle_wines() -> list[dict]:
    meta = [
        ("地狱园干型雷司令", "HÖLLE Riesling trocken", "单一园特级园 Hölle · 干型", "雷司令", "10月底手工采；压榨前带皮浸渍30小时；9个月德国橡木桶"),
        ("地狱园雷司令逐串精选", "HÖLLE Riesling Auslese", "单一园特级园 Hölle · Auslese", "雷司令", "晚采手工逐串；带皮浸渍24小时；桶中陈酿5个月"),
        ("地狱园雷司令贵腐逐串精选", "HÖLLE Riesling Beerenauslese", "单一园特级园 Hölle · Beerenauslese", "雷司令", "贵腐逐粒精选；桶中陈酿5个月"),
        ("地狱园黑皮诺", "HÖLLE Spätburgunder", "单一园特级园 Hölle", "黑皮诺", "近50年树龄老克隆、产量15–25 hl/ha（资料口径）；22个月法国橡木桶"),
        ("城堡山园施埃博逐串精选", "SCHLOSSBERG Scheurebe Auslese", "单一园特级园 Schlossberg · Auslese", "施埃博", "完全成熟葡萄；桶中陈酿5个月"),
        ("预言园干型雷司令", "PROBSTEY Riesling", "单一园特级园 Probstey · 干型", "雷司令", "10月下旬手工采；带皮浸渍18小时；9个月德国橡木桶"),
        ("预言园黑皮诺", "PROBSTEY Spätburgunder", "单一园特级园 Probstey", "黑皮诺", "9月中旬手工采、去梗；带皮自发发酵4周；22个月法国橡木桶"),
        ("村级干型雷司令", "SAULHEIM Riesling Kalkstein", "村级 · 石灰岩", "雷司令", "10月底手工采；带皮浸渍24小时；60%不锈钢罐+40%老橡木桶自然发酵，桶中7个月"),
        ("村级黑皮诺", "SAULHEIM Spätburgunder Kalkstein", "村级 · 石灰岩", "黑皮诺", "10月初手工采；带皮自发发酵4周、每日压帽3次；新桶33%+旧桶67%，22个月"),
        ("酒庄级干型雷司令", "THÖRLE Riesling trocken", "酒庄级 Gutswein · 干型", "雷司令", "10月初手工采；带皮浸渍10小时；90%不锈钢罐+10%德国橡木桶，6个月"),
        ("酒庄级半干雷司令", "THÖRLE Riesling feinherb", "酒庄级 · 半干", "雷司令", "10月初手工采；带皮浸渍14小时；不锈钢酒糟4个月100%自发发酵，5个月"),
        ("酒庄级霞多丽", "THÖRLE Chardonnay", "酒庄级", "霞多丽", "三地块手工采；带皮浸渍18小时；橡木桶自然发酵，酒糟上7个月"),
        ("酒庄级黑皮诺", "THÖRLE Spätburgunder", "酒庄级", "黑皮诺", "9月下旬手工采；带皮自发发酵4周；新桶15%+旧桶85%，22个月"),
        ("珍藏干型霞多丽", "RÉSERVE Chardonnay", "珍藏 · Hölle 园", "霞多丽", "勃艮第克隆、28年树龄（资料口径）；9个月法国橡木桶"),
        ("雷司令晚收", "THÖRLE Riesling Spätlese", "酒庄级 · 晚收", "雷司令", "老藤小浆果；整串压榨+带皮浸渍；残糖约70–90 g/L 时降温停发酵，5个月"),
    ]
    wines = []
    for stem, en, typ, grape, winemaking in meta:
        path = TXT / f"{stem}.txt"
        aroma = ""
        if path.exists():
            text = path.read_text(encoding="utf-8")
            aroma = seg(text, "葡萄酒特征", ("酿造工艺", "专家酒评", "产地", "陈酿"), 110)
        wines.append({
            "name_zh": en, "name_en": en, "appellation": "Saulheim, Rheinhessen",
            "type": typ, "grapes": grape, "winemaking": winemaking,
            **({"aroma": aroma} if aroma else {}),
        })
    return wines


def W(wid, zh, en, parents, centroid, csrc, grapes, notes, src, estates=None,
      sustainable=None, wines=None, gallery=None, aliases=None):
    attrs = {
        "centroid": centroid, "centroid_source": csrc, "size_class": "S",
        "grapes": [{"zh": z, "en": e} for z, e in grapes],
        "verification": {
            "coordinates": {"status": "unverified", "source": csrc, "evidence": None},
            "profile": {"status": "pending", "note": f"BetterWine 资料拆解（{src}，2026-12-16）；数字为资料方自述，待官方资料复核。"},
        },
    }
    if estates:
        attrs["estates"] = estates
    if sustainable:
        attrs["sustainable"] = sustainable
    if wines:
        attrs["wines"] = wines
    if gallery:
        attrs["gallery"] = gallery
    return {
        "entity_type": "winery", "id": wid,
        "name": {"zh": zh, "en": en, **({"aliases": aliases} if aliases else {})},
        "parent_ids": parents, "related_ids": [], "attributes": attrs,
        "verification_status": "pending", "source_ids": ["src-wikidata"],
        "license_status": "restricted", "updated_at": "2026-12-16T00:00:00Z",
        "notes": notes,
    }


def g(src_path: str, name: str) -> dict:
    return {"src": src_path, "caption": name}


ENTITIES = [
    W("winery-thorle", "托尔勒酒庄", "Weingut Thörle", ["region-rheinhessen"], [8.18, 49.89],
      "manual-approx (Saulheim)",
      [("雷司令", "Riesling"), ("黑皮诺", "Spätburgunder"), ("霞多丽", "Chardonnay"), ("施埃博", "Scheurebe")],
      "位于莱茵黑森绍尔海姆的家族酒庄；三块特级园 Hölle（150–225m 南坡、白垩石灰岩）、Schlossberg（170–230m 西坡、重黏土）、Probstey（南坡坡度达35%、黄沙石灰岩，13世纪修道院文献）及村级/酒庄级系列。15 张酒款单页拆解建档。",
      "德国/酒庄级·地狱园·城堡山园·预言园等15张单页PDF",
      estates={"vineyards": "Hölle / Schlossberg / Probstey 三特级园 + 村级与酒庄级地块",
               "soils": "白垩-石灰岩为主，混黏土与壤土；Probstey 为黄沙与石灰岩（单页口径）",
               "levels": "Gutswein 酒庄级 / Ortswein 村级 / 单一园特级园；Auslese、Beerenauslese、Spätlese 按-Prädikat 分级"},
      wines=thorle_wines(),
      gallery=[g("/assets/thorle/sheet-01.jpg", "Hölle 干型雷司令酒款单页（品牌资料页）"),
               g("/assets/thorle/sheet-06.jpg", "Probstey 干型雷司令酒款单页（品牌资料页）"),
               g("/assets/thorle/sheet-05.jpg", "Schlossberg 施埃博逐串精选酒款单页（品牌资料页）")],
      aliases=["THÖRLE", "托尔勒庄园"]),
    W("winery-el-coto", "雄鹿堡", "El Coto de Rioja", ["region-rioja"], [-2.44, 42.51],
      "manual-approx (Oyón)",
      [("丹魄", "Tempranillo"), ("格拉西亚诺", "Graciano"), ("维尤拉", "Viura"), ("弗德乔", "Verdejo"), ("长相思", "Sauvignon Blanc")],
      "1970 年成立于里奥哈奥永（Oyón）的酒庄，坐落于 1548 年伊玛兹修道院旧址；葡萄园 730 公顷分布于上里奥哈、东里奥哈与阿拉维萨三子产区（演示口径）。隶属 Baron de Ley 集团（PPT 口径）。",
      "雄鹿堡.pptx（24页）",
      estates={"founded": 1970, "vineyard_ha": 730, "highest_vineyard": "Carbonera 碳博内拉园约840m（PPT 口径，称里奥哈海拔最高园）",
               "winemaker": "技术总监 César Fernández（PPT）"},
      wines=[
        {"name_zh": "雄鹿堡白葡萄酒", "name_en": "El Coto Blanco", "appellation": "Rioja", "type": "干白", "grapes": "维尤拉、弗德乔、长相思", "winemaking": "上里奥哈高海拔园葡萄惰性气体冷藏，全程低温酿造（PPT）", "aroma": "白色水果香", "palate": "新鲜柑橘风味、清爽易饮", "serving_temp": "7–8℃", "pairing": "各类海鲜烧烤（PPT）"},
        {"name_zh": "雄鹿堡陈酿红葡萄酒", "name_en": "El Coto Crianza", "appellation": "Rioja", "type": "陈酿红", "grapes": "丹魄", "alcohol": "13.5%（PPT）", "winemaking": "225L 美国橡木桶至少12个月 + 瓶陈至少6个月", "aroma": "樱桃红带石榴红调；清新果香、香草与烤橡木", "palate": "丝滑，香料风味持久"},
        {"name_zh": "雄鹿堡伊玛兹珍藏红葡萄酒", "name_en": "El Coto Imaz Reserva", "appellation": "Rioja", "type": "珍藏红", "grapes": "丹魄", "alcohol": "13.5%（PPT）", "winemaking": "225L 美国橡木桶至少18个月 + 瓶陈至少18个月", "aroma": "深樱桃红带石榴调；成熟果香与可可", "palate": "饱满强劲而醇和，单宁成熟、酸度适中"},
        {"name_zh": "雄鹿堡伊玛兹特级珍藏红葡萄酒", "name_en": "El Coto Imaz Gran Reserva", "appellation": "Rioja", "type": "特级珍藏红", "grapes": "丹魄、格拉西亚诺", "alcohol": "13.5%（PPT）", "winemaking": "美法橡木桶至少24个月 + 瓶陈至少36个月", "aroma": "宝石红带褐调；红水分果干、烘烤椰子与皮革湿土等三类香", "palate": "圆润，单宁丝滑，余味持久"},
        {"name_zh": "雄鹿堡瑞尔红葡萄酒", "name_en": "Coto Real", "appellation": "Rioja", "type": "高端红（COTO REAL）", "grapes": "丹魄", "alcohol": "14%（PPT）", "winemaking": "多产地/多桶匠/多烘烤度桶陈24个月，不经下胶过滤，瓶陈至少18个月", "aroma": "深樱桃红；红色森林浆果与摩卡咖啡", "palate": "饱满丝滑，余味悠长"},
      ],
      gallery=[g("/assets/el-coto/slide6-0-image11.jpg", "雄鹿堡葡萄园（品牌PPT）"),
               g("/assets/el-coto/slide4-0-image8.jpg", "酒庄历史页影像（品牌PPT）")],
      aliases=["EL COTO DE RIOJA", "El Coto"]),
    W("winery-donnafugata", "多娜佳塔", "Donnafugata", ["region-sicily"], [12.43, 37.80],
      "manual-approx (Marsala winery)",
      [("卡利坎特", "Carricante"), ("马斯卡斯奈莱洛", "Nerello Mascalese"), ("弗拉帕托", "Frappato"), ("黑珍珠", "Nero d'Avola"), ("霞多丽", "Chardonnay"), ("亚历山大麝香", "Muscat of Alexandria")],
      "西西里 Rallo 家族酒庄（PPT 称160年历史、四五代人经营，待核）：五大产区——Contessa Entellina 实验田与夜采霞多丽、Marsala 1851 古老酒厂、Pantelleria 低矮藤 alberello（UNESCO 非遗栽培法）、Etna DOC（Carricante+Nerello Mascalese）、Vittoria（Frappato+Nero d'Avola）。酒名源自 Tomasi di Lampedusa《豹》与“逃亡的女人”传说（PPT 叙事）。",
      "Donnafugata-资料中文.pptx（26页）",
      estates={"zones": "Contessa Entellina / Marsala / Pantelleria / Etna / Vittoria 五区（PPT）",
               "practices": "Contessa Entellina 霞多丽夜采保香；全园禁用除草剂化肥、综合虫害监测（PPT 口径）"},
      gallery=[g("/assets/donnafugata/slide18-0-image38.jpg", "Marsala 家族古老酒厂（品牌PPT）"),
               g("/assets/donnafugata/slide16-0-image32.jpg", "Pantelleria 亚历山大麝香园（品牌PPT）"),
               g("/assets/donnafugata/slide3-0-image11.jpg", "西西里岛（品牌PPT）")],
      aliases=["DONNAFUGATA", "多娜佳塔酒庄"]),
    W("winery-val-des-pins", "松谷庄", "Celliers du Val des Pins", ["region-languedoc"], [3.95, 43.75],
      "manual-approx (Montaud, Hérault)",
      [("西拉", "Syrah"), ("歌海娜", "Grenache"), ("梅洛", "Merlot"), ("赤霞珠", "Cabernet Sauvignon"), ("维奥尼", "Viognier"), ("霞多丽", "Chardonnay")],
      "1938 年蒙托酿酒合作社起家，1990 年代三家合作社合并；今约600公顷葡萄园、百余位种植者（画册口径）。旗下两个小产区：Grès de Montpellier（约10公顷，渐新世红泥灰岩+硅质砾石层）与 Saint-Drézéry（70–160m 南向红土坡、鹅卵石、海洋性微气候夜凉）。酒款单页分区建档至 IGP/AOP 三个层级。",
      "南法/VP酒庄.pdf（22页画册）",
      estates={"founded": 1938, "vineyard_ha": 600, "appellations": "IGP / Languedoc AOP / Grès de Montpellier / Saint-Drézéry",
               "soils": "黏土-石灰岩、砾岩；Grès 区为红泥灰岩与硅质卵石冲积层（画册口径）"},
      wines=[
        {"name_zh": "小松树梅洛", "name_en": "Le Pin de Malige Merlot", "appellation": "IGP", "type": "干红", "grapes": "100% 梅洛", "alcohol": "14.0%（画册）", "aroma": "新鲜红色果香与香料", "palate": "可口宜人；限产65 hl/ha"},
        {"name_zh": "小松树赤霞珠", "name_en": "Le Pin de Malige Cabernet Sauvignon", "appellation": "IGP", "type": "干红", "grapes": "100% 赤霞珠", "alcohol": "14.0%（画册）", "aroma": "成熟果香、辛香料与青椒", "palate": "构架清晰；限产65 hl/ha"},
        {"name_zh": "小松树维蒙蒂诺", "name_en": "Le Pin de Malige Vermentino", "appellation": "IGP", "type": "干白", "grapes": "100% 维蒙蒂诺", "alcohol": "12.5%（画册）", "aroma": "柑橘、梨与菠萝", "palate": "香脆爽口"},
        {"name_zh": "松谷庄40号梅洛", "name_en": "Val des Pins Merlot Nº40", "appellation": "IGP", "type": "干红", "grapes": "100% 梅洛", "alcohol": "14.5%（画册）", "winemaking": "40%酒液法国橡木桶陈酿9个月", "aroma": "覆盆子、烤面包、香草", "palate": "葡萄本味与橡木风味平衡；限产55 hl/ha"},
        {"name_zh": "松谷庄云雾混酿", "name_en": "Val des Pins Cuvée Nuage", "appellation": "IGP", "type": "干红", "grapes": "60% 赤霞珠 + 40% 梅洛", "alcohol": "14.0%（画册）", "winemaking": "法国橡木桶陈酿9个月", "aroma": "黑色水果、辛香料、烘烤与香草", "palate": "精选成熟度葡萄；限产45 hl/ha"},
        {"name_zh": "松谷庄朗格多克红", "name_en": "Val des Pins Languedoc", "appellation": "Languedoc AOP", "type": "干红", "grapes": "60% 歌海娜 + 40% 西拉", "alcohol": "14.5%（画册）", "winemaking": "精选坡地园；法国橡木桶9个月", "palate": "橡木风味充沛；限产45 hl/ha"},
        {"name_zh": "松谷庄蒙彼利埃砂岩红", "name_en": "Val des Pins Grès de Montpellier", "appellation": "Grès de Montpellier", "type": "干红", "grapes": "70% 西拉 + 30% 歌海娜", "alcohol": "14.0%（画册）", "winemaking": "水泥窖带酒泥培养9个月", "aroma": "优雅花香", "palate": "精选成熟葡萄；限产38 hl/ha"},
        {"name_zh": "松谷庄圣德泽伊红", "name_en": "Val des Pins Saint-Drézéry", "appellation": "Saint-Drézéry", "type": "干红", "grapes": "80% 西拉 + 20% 歌海娜", "alcohol": "14.0%（画册）", "winemaking": "旧法国橡木桶陈酿12个月", "palate": "南向红土坡与鹅卵石赋予强大酒体与精致香气；限产35 hl/ha"},
      ],
      gallery=[g("/assets/val-des-pins/page11.jpg", "Pic Saint-Loup—Saint-Christol 之间园地（品牌画册页）"),
               g("/assets/val-des-pins/page13.jpg", "Grès de Montpellier 砂岩区（品牌画册页）"),
               g("/assets/val-des-pins/page3.jpg", "蒙彼利埃北行葡萄园风貌（品牌画册页）")],
      aliases=["VAL DES PINS", "松谷庄酒庄"]),
    W("winery-boudau", "宝豆酒庄", "Domaine Boudau", ["region-languedoc"], [2.59, 42.81],
      "manual-approx (Maury area; town per appellation geography, pending)",
      [("黑歌海娜", "Grenache Noir"), ("佳丽酿", "Carignan"), ("西拉", "Syrah"), ("麝香", "Muscat")],
      "鲁西荣 Côtes du Roussillon Villages 家族酒庄：创办人 Hippolyte Boudau 1920年代起家，其子倾向干白的选种与黑歌海娜石灰质土壤种植、扩至66公顷（画册叙事，数字待核）；后以天然甜酒 VDN 与 Muscat 著称。人工采收自8月下旬至10月，限产、不用除草剂（画册口径）。",
      "法国宝豆酒庄.pdf（12页扫描画册，首页/酒款页转图识别）",
      estates={"appellation": "Côtes du Roussillon Villages AOP", "specialty": "天然甜葡萄酒 VDN 与 Muscat（画册口径）"},
      wines=[{"name_zh": "宝豆柯尔特干红", "name_en": "Boudau Clot del Pila", "appellation": "Côtes du Roussillon Villages AOP", "type": "干型红葡萄酒", "grapes": "佳丽酿、黑歌海娜、西拉（画册页）", "alcohol": "14.5%（画册页）", "serving_temp": "18–20℃（画册页）", "pairing": "烤乳鸽、萨拉米肠（画册页）"}],
      gallery=[g("/assets/boudau/page1.jpg", "鲁西荣葡萄园公路景（品牌画册页）"),
               g("/assets/boudau/page4.jpg", "Clot del Pila 干红酒款页（品牌画册）")],
      aliases=["DOMAINE BOUDAU"]),
    W("winery-vineland", "威兰德酒庄", "Vineland Estates Winery", ["region-niagara"], [-79.07, 43.26],
      "manual-approx (Niagara-on-the-Lake)",
      [("维达尔", "Vidal"), ("卡贝纳佛朗", "Cabernet Franc"), ("约翰尼斯堡雷司令", "Johannisberg Riesling")],
      "1979 年创立于安大略尼亚加拉半岛（约145英亩、VQA 认证，画册口径），以冰酒著称；半岛北部受安大略湖湖效与尼亚加拉断崖气流庇护，冬季严寒利于冰葡萄——画册对湖效/断崖微气候有专段叙述。品种字段为尼亚加拉冰酒常见品种框架，逐款待官方酒款页复核。",
      "加拿大威兰德酒庄.pdf（21页扫描画册，p1–2转图）",
      estates={"founded": 1979, "vineyard": "约145英亩（画册口径）", "system": "VQA 酒商质量联盟认证体系（画册：安大略3个DVA 尼亚加拉半岛/皮利岛/伊利湖北岸；BC 4个DVA）"},
      wines=[{"name_zh": "威兰德冰酒", "name_en": "Vineland Icewine (VQA)", "appellation": "Niagara Peninsula VQA", "type": "冰葡萄酒", "grapes": "品种明细画册未逐款注明，待核", "winemaking": "冬季严寒中冰葡萄采收酿造（画册主诉）"}],
      gallery=[g("/assets/vineland/page1.jpg", "威兰德酒庄冬景封面（品牌画册页）"),
               g("/assets/vineland/page2.jpg", "冰葡萄与雪地酒庄铭牌（品牌画册页）")],
      aliases=["VINELAND ESTATES WINERY", "加拿大威兰德酒庄"]),
    W("winery-cono-sur", "柯诺苏", "Cono Sur", ["country-chile"], [-70.65, -33.45],
      "manual-approx (Santiago; multi-valley estate, site pending)",
      [("黑皮诺", "Pinot Noir"), ("霞多丽", "Chardonnay"), ("赤霞珠", "Cabernet Sauvignon")],
      "1993 年创立的智利大型酒庄集团（画册口径：智利40多个葡萄园、南北1400公顷）。以黑皮诺创新叙事著称：1999 年启动黑皮诺项目、2003 年推出智利首款顶级黑皮诺、2012 年瑜伽般低干预酿造叙事（画册页）。有机认证与碳中和叙事见画册 p3。",
      "【丰德酒业】柯诺苏2019.03.pdf（8页扫描画册，p1转图）",
      estates={"founded": 1993, "vineyards": "智利40+葡萄园、约1400公顷（画册口径）",
               "sustainability": "有机认证、碳中和叙事（画册页，待证）"},
      wines=[{"name_zh": "O C I O 黑皮诺", "name_en": "Cono Sur O C I O Pinot Noir", "appellation": "智利（画册未标谷）", "type": "干红", "grapes": "黑皮诺"}],
      gallery=[g("/assets/cono-sur/page1.jpg", "O C I O 黑皮诺瓶图（品牌画册封面）")],
      aliases=["CONO SUR", "柯诺苏酒庄"]),
    W("winery-misty-cove", "雾湾", "Misty Cove Wines", ["region-marlborough"], [173.99, -41.51],
      "manual-approx (Blenheim, Marlborough)",
      [("长相思", "Sauvignon Blanc"), ("黑皮诺", "Pinot Noir")],
      "注意：源文件名为“雾湾酒庄介绍”，内页主体为 Misty Cove Wines（马尔堡），创办人 Andrew Bailey（曾为职业板球运动员，2008 年创品牌，2012 年回新西兰专注葡萄园与酿造；画册叙事）。与 Cloudy Bay 云雾之湾为不同酒庄，本档按内页实名建档。马尔堡多片葡萄园、不同区位与土壤布局（画册口径）。品种为马尔堡框架，具体酒款待官网复核。",
      "雾湾酒庄介绍-中文版.pdf（20页扫描画册，p1转图；文件名与酒庄实名不符，已在档案注明）",
      estates={"founded": 2008, "region_focus": "Marlborough 多区位葡萄园组合（画册口径）"},
      gallery=[g("/assets/misty-cove/page1.jpg", "马尔堡峡湾水景（品牌画册封面，避开人物页）")],
      aliases=["MISTY COVE WINES"]),
    W("winery-otu", "优途酒庄", "O:Tu Wines", ["region-marlborough"], [173.99, -41.51],
      "manual-approx (Blenheim, Marlborough)",
      [("长相思", "Sauvignon Blanc"), ("灰皮诺", "Pinot Gris"), ("黑皮诺", "Pinot Noir"), ("西拉", "Syrah"), ("霞多丽", "Chardonnay"), ("美乐", "Merlot")],
      "新西兰马尔堡 O:Tu（优途）酒庄集团（MWE）中国销售表拆解：马尔堡与霍克斯湾双产区，Estate/Limited Release/Single Vineyard/Reserve/Prestige 等级别线。价格列已按治理规则剔除，仅保留酒款名、级别、产区、品种、年份、酒精度。",
      "OTU.jpg（销售价格表图片，仅取非价格字段）",
      wines=[
        {"name_zh": "O:TU 经典长相思干白", "name_en": "O:Tu Estate Sauvignon Blanc", "appellation": "Marlborough", "type": "Estate · 2022 · 12.5%（表内字段）", "grapes": "100% 长相思"},
        {"name_zh": "O:TU 经典灰皮诺干白", "name_en": "O:Tu Estate Pinot Gris", "appellation": "Marlborough", "type": "Estate · 2022 · 12.5%", "grapes": "100% 灰皮诺"},
        {"name_zh": "O:TU 限量长相思干白", "name_en": "O:Tu Limited Release Sauvignon Blanc", "appellation": "Marlborough", "type": "Limited Release · 2021 · 13%", "grapes": "100% 长相思"},
        {"name_zh": "O:TU 精品长相思干白", "name_en": "O:Tu Single Vineyard Sauvignon Blanc", "appellation": "Marlborough", "type": "Single Vineyard · 2015 · 13%", "grapes": "100% 长相思"},
        {"name_zh": "O:TU 限量白中白起泡酒", "name_en": "O:Tu Limited Release Blanc de Blancs Sparkling", "appellation": "Marlborough", "type": "Limited Release · 2018 · 13%", "grapes": "霞多丽"},
        {"name_zh": "O:TU 名庄长相思干白", "name_en": "O:Tu Prestige Sauvignon Blanc", "appellation": "Marlborough", "type": "Prestige · 2015 · 14%", "grapes": "100% 长相思"},
        {"name_zh": "O:TU 经典黑皮诺干红", "name_en": "O:Tu Estate Pinot Noir", "appellation": "Marlborough", "type": "Estate · 2017/2018 · 12.5%", "grapes": "100% 黑皮诺"},
        {"name_zh": "O:TU 限量黑皮诺干红", "name_en": "O:Tu Limited Release Pinot Noir", "appellation": "Marlborough", "type": "Limited Release · 2021 · 13%", "grapes": "100% 黑皮诺"},
        {"name_zh": "O:TU 限量西拉干红", "name_en": "O:Tu Limited Release Syrah", "appellation": "Hawke's Bay", "type": "Limited Release · 2018 · 13%", "grapes": "100% 西拉"},
        {"name_zh": "O:TU 珍藏高尔夫干红", "name_en": "O:Tu Reserve Syrah", "appellation": "Hawke's Bay", "type": "Reserve · 2018 · 13%", "grapes": "100% 西拉"},
      ],
      aliases=["O:TU", "优途酒庄"]),
    W("winery-eguren-ugarte", "埃古伦佳特", "Eguren Ugarte", ["appellation-rioja-alavesa"], [-2.58, 42.55],
      "manual-approx (Rioja Alavesa; town pending)",
      [("丹魄", "Tempranillo")],
      "里奥哈阿拉维萨家族酒庄（长图销售单拆解，仅取技术字段，价格剔除）。“周年纪念/老藤系列”40/50/80 对应葡萄树树龄：刻意不过滤、较短桶陈与微氧化，转而追求风土与品种（长图叙事）。长图下段酒款未逐页转录，待补。",
      "微信图片_20210617160425.jpg（Eguren Ugarte 销售单长图，仅取非价格字段）",
      wines=[
        {"name_zh": "埃古伦佳特40红葡萄酒", "name_en": "Eguren Ugarte Cuarenta 40", "appellation": "Rioja Alavesa", "type": "干红 · 2018 · 13%（单页字段）", "grapes": "100% 丹魄", "winemaking": "法国桶（第二年使用）3个月 + 瓶陈5个月", "serving_temp": "14℃（单页字段）"},
        {"name_zh": "埃古伦佳特50红葡萄酒", "name_en": "Eguren Ugarte Cincuenta 50", "appellation": "Rioja Alavesa", "type": "老藤系列 · 50年树龄概念", "grapes": "丹魄为主（单页细节待补）"},
        {"name_zh": "埃古伦佳特80红葡萄酒", "name_en": "Eguren Ugarte Ochenta 80", "appellation": "Rioja Alavesa", "type": "老藤系列 · 80年树龄概念", "grapes": "丹魄为主（单页细节待补）"},
      ],
      aliases=["EGUREN UGARTE"]),
    W("winery-finca-abril", "四月庄园", "Finca Abril", ["region-uco-valley"], [-69.08, -33.72],
      "manual-approx (La Consulta, Uco Valley)",
      [("马尔贝克", "Malbec")],
      "阿根廷门多萨优克山谷拉孔苏尔塔（La Consulta）酒庄（长图销售单拆解，仅取技术字段，价格剔除）。园海拔1034米、22年树龄、高架；手工剪摘入10kg盒，分选后不锈钢发酵，低单宁取向（单页叙事）。长图下段未逐页转录。",
      "微信图片_20210617160341.jpg（Finca Abril 销售单长图，仅取非价格字段）",
      estates={"vineyard": "La Consulta, Uco Valley，海拔1034m（单页口径）"},
      wines=[
        {"name_zh": "四月庄园思乡曲马尔贝克", "name_en": "Finca Abril Parcela F Malbec", "appellation": "Uco Valley", "type": "干红 · 2019 · 13.4%（单页字段）", "grapes": "100% 马尔贝克", "winemaking": "手工采、去梗后24–26℃不锈钢发酵约7天（无表皮发酵叙事）；10%酒液三次用桶陈3个月", "palate": "光滑活泼直接，适合小吃、比萨、意面与三明治（单页）", "serving_temp": "13–15℃（单页）"},
        {"name_zh": "四月庄园小夜曲马尔贝克", "name_en": "Finca Abril Terroir Malbec", "appellation": "Uco Valley", "type": "干红 · 2018 · 14.5%（单页字段）", "grapes": "100% 马尔贝克", "winemaking": "低温发酵+放血法，9℃预浸渍冷浸后发酵，地下酒窖法国桶陈12个月（单页）", "aroma": "浓郁红果、李子与紫罗兰", "serving_temp": "16–18℃（单页）"},
      ],
      aliases=["FINCA ABRIL"]),
]


def arg_wineries() -> list[dict]:
    # Centroids reuse parent-region centroids (manual-approx) read from seeds.
    cents = {}
    for fname in ("regions.json", "regions-more.json", "appellations-w4.json"):
        p = ROOT / "data" / "seed" / fname
        if p.exists():
            for e in json.loads(p.read_text(encoding="utf-8")).get("entities", []):
                c = (e.get("attributes") or {}).get("centroid")
                if c:
                    cents[e["id"]] = c
    src = "2021 阿根廷葡萄酒峰会手册（16页）"

    def ac(wid, zh, en, parent, grapes, notes, estates=None, wines=None, aliases=None):
        c = cents.get(parent, [-68.85, -32.89])
        e = W(wid, zh, en, [parent], c, f"manual-approx ({parent} centroid)", grapes, notes, src,
              estates=estates, wines=wines, aliases=aliases)
        return e

    return [
        ac("winery-catena-zapata", "卡帝娜萨帕塔", "Catena Zapata", "region-uco-valley",
           [("马尔贝克", "Malbec"), ("赤霞珠", "Cabernet Sauvignon"), ("霞多丽", "Chardonnay")],
           "1902 年创建的阿根廷家族酒庄（手册）：以复兴马尔贝克与安第斯山麓极高海拔风土闻名；Adrianna Vineyard 海拔近5000英尺被手册称为“南美特级园”（修辞口径）。旁系含圣胡安 Pyros（Pedernal Valley 石灰岩冷凉谷）等品牌线（手册）。",
           estates={"founded": 1902, "vineyards": "门多萨著名 GI 1050–1700m 不同冷凉气候地块（手册口径）"},
           wines=[{"name_zh": "Adrianna Vineyard 系列", "name_en": "Adrianna Vineyard", "appellation": "Tupungato / Gualtallary 一带（手册叙事）", "type": "高海拔单园系列", "grapes": "马尔贝克等（逐款待核）"}],
           aliases=["CATENA ZAPATA", "卡帝娜酒庄"]),
        ac("winery-luigi-bosca", "路易波斯卡", "Luigi Bosca", "appellation-lujan-de-cuyo",
           [("马尔贝克", "Malbec"), ("赤霞珠", "Cabernet Sauvignon")],
           "1901 年 Don Leoncio Arizu 创建、现由第四代家族管理的门多萨酒庄（手册）；1989 年参与创立阿根廷第一个 DOC 卢汉德库约。有机/可持续等细节待官网复核。",
           estates={"founded": 1901, "note": "参与创立 Luján de Cuyo DOC（1989，手册口径）"},
           wines=[{"name_zh": "路易波斯卡马尔贝克", "name_en": "Luigi Bosca Malbec", "appellation": "Luján de Cuyo / Mendoza", "type": "干红（手册酒单页出现）", "grapes": "马尔贝克"}],
           aliases=["LUIGI BOSCA", "波斯卡酒庄"]),
        ac("winery-caro", "凯洛酒庄", "Bodegas CARO", "appellation-lujan-de-cuyo",
           [("赤霞珠", "Cabernet Sauvignon"), ("马尔贝克", "Malbec")],
           "DBR Lafite（拉菲罗斯柴尔德集团）与 Catena 家族 1999 年合资（手册）：Catena 提供门多萨高海拔风土与马尔贝克土壤知识，DBR 提供赤霞珠种植酿造与混酿专长。园选 Luján de Cuyo 1000–1100m 与 Uco Valley 1100–1400m（手册）。",
           estates={"founded_partnership": 1999, "vineyards": "Luján de Cuyo 1000–1100m；Uco Valley (Tunuyán/Tupungato/San Carlos) 1100–1400m（手册）"},
           wines=[{"name_zh": "凯洛混酿红葡萄酒", "name_en": "CARO (Cabernet Sauvignon–Malbec blend)", "appellation": "Mendoza", "type": "混酿红", "grapes": "赤霞珠 + 马尔贝克（手册定位）"}],
           aliases=["BODEGAS CARO", "拉菲罗斯柴尔德凯洛"]),
        ac("winery-salentein", "萨兰亭", "Bodegas Salentein", "region-uco-valley",
           [("马尔贝克", "Malbec"), ("霞多丽", "Chardonnay"), ("黑皮诺", "Pinot Noir")],
           "1990 年代末起在优克山谷开拓高海拔种植的家族酒庄（手册称优克山谷最大酒庄、庄园地块1050–1700m 冷凉气候）。酿酒师 José Galante 被手册称为“阿根廷现代酿酒之父”（修辞）。姐妹品牌 Callia（圣胡安）与 Pyros（Pedernal Valley）。",
           estates={"vineyards": "Uco Valley 1050–1700m 多地块（手册口径）", "winemaker": "José (Pepe) Galante（手册）"},
           aliases=["SALENTEIN", "萨兰亭酒庄"]),
        ac("winery-el-esteco", "艾斯德科", "El Esteco", "region-cafayate",
           [("特浓情", "Torrontés"), ("马尔贝克", "Malbec"), ("赤霞珠", "Cabernet Sauvignon"), ("品丽珠", "Cabernet Franc"), ("丹娜", "Tannat")],
           "佩娜弗洛集团旗下酒庄，位于卡尔查基山谷核心、海拔约1700m 大陆沙漠气候（手册）。基本品种含特浓情、马尔贝克、赤霞珠、品丽珠与丹娜。",
           estates={"altitude": "约1700m（手册口径）", "group": "Grupo Peñaflor"},
           wines=[
             {"name_zh": "艾斯德科老藤特浓情", "name_en": "El Esteco Old Vines Torrontés", "appellation": "Calchaquí Valley / Cafayate", "type": "干白 · 13.5%（手册页）", "grapes": "特浓情"},
             {"name_zh": "艾斯德科老藤马尔贝克", "name_en": "El Esteco Old Vines Malbec", "appellation": "Calchaquí Valley / Cafayate", "type": "干红 · 14.5%（手册页）", "grapes": "马尔贝克"},
             {"name_zh": "艾斯德科至高红葡萄酒", "name_en": "El Esteco Altimus", "appellation": "Calchaquí Valley / Cafayate", "type": "高端混酿 · 15%（手册页）", "grapes": "马尔贝克、赤霞珠、品丽珠、丹娜"},
           ], aliases=["EL ESTECO"]),
        ac("winery-las-moras", "黑莓酒庄", "Finca Las Moras", "country-argentina",
           [("西拉", "Syrah"), ("马尔贝克", "Malbec"), ("赤霞珠", "Cabernet Sauvignon")],
           "以 Pedernal Valley（火石谷）石灰质高海拔与大昼夜温差为卖点的阿根廷畅销品牌（手册：销量称阿根廷最佳，Nielsen 2019 口径待核）。产品线含 Alma Mora、Dadá、Gran Syrah 等（手册）。",
           estates={"region_focus": "Pedernal Valley, San Juan（手册）"},
           wines=[{"name_zh": "黑莓大西拉", "name_en": "Finca Las Moras Gran Syrah", "appellation": "Pedernal Valley, San Juan", "type": "干红", "grapes": "西拉", "note": "手册称其为新世界最佳西拉（2014 口径）"}],
           aliases=["FINCA LAS MORAS"]),
        ac("winery-falasco", "法拉斯科", "Falasco Wines", "region-uco-valley",
           [("马尔贝克", "Malbec"), ("霞多丽", "Chardonnay"), ("品丽珠", "Cabernet Franc"), ("赤霞珠", "Cabernet Sauvignon")],
           "1939 年起的家族企业、第四代经营（手册），年产约50万瓶（手册口径）。Hermandad（爱曼德）系列来自优克山谷（手册酒单页）。",
           estates={"founded": 1939, "yield": "约500,000瓶/年（手册口径）"},
           wines=[
             {"name_zh": "法拉斯科爱曼德马尔贝克", "name_en": "Falasco Hermandad Malbec", "appellation": "Uco Valley", "type": "干红", "grapes": "马尔贝克"},
             {"name_zh": "法拉斯科爱曼德霞多丽", "name_en": "Falasco Hermandad Chardonnay", "appellation": "Uco Valley", "type": "干白", "grapes": "霞多丽"},
             {"name_zh": "法拉斯科爱曼德品丽珠", "name_en": "Falasco Hermandad Cabernet Franc", "appellation": "Uco Valley", "type": "干红", "grapes": "品丽珠"},
             {"name_zh": "法拉斯科爱曼德混酿", "name_en": "Falasco Hermandad Blend", "appellation": "Uco Valley", "type": "混酿红", "grapes": "45%马尔贝克、30%赤霞珠等（手册页残缺，余待核）"},
           ], aliases=["FALASCO", "法拉斯科葡萄酒"]),
        ac("winery-ramanegra", "藤说酒庄", "Rama Negra", "appellation-lujan-de-cuyo",
           [("马尔贝克", "Malbec"), ("赤霞珠", "Cabernet Sauvignon")],
           "1937 年建厂、Luján de Cuyo 约300公顷自有葡萄园（手册）：安第斯雪山灌溉、干燥山地气候与高日照。产品四线（手册）：100%品种经典、珍藏、单一园与顶级 Altisimo。",
           estates={"founded": 1937, "vineyard_ha": 300},
           wines=[{"name_zh": "藤说 Altisimo 顶级红", "name_en": "Rama Negra Altisimo", "appellation": "Luján de Cuyo", "type": "顶级系列（手册四线之一）", "grapes": "待核"}],
           aliases=["RAMANEGRA", "藤说"]),
        ac("winery-rutini", "瑞帝利", "Rutini Wines", "region-uco-valley",
           [("马尔贝克", "Malbec"), ("赤霞珠", "Cabernet Sauvignon"), ("霞多丽", "Chardonnay")],
           "Felipe Rutini 创立、1925 年率先在优克山谷种葡萄（手册叙事）；Tupungato 新厂 2008 年动工（手册），葡萄园海拔1050–1200m、逾400公顷（手册口径）。首席酿酒师 Mariano Di Paola（1993 年起，手册）。",
           estates={"altitude": "1050–1200m（手册口径）", "pioneer": "1925 年优克山谷先行种植（手册叙事）"},
           wines=[{"name_zh": "Felipe Rutini 旗舰系列", "name_en": "Felipe Rutini", "appellation": "Uco Valley / Mendoza", "type": "顶级系列（手册称 Tupungato 厂生产）", "grapes": "待逐款核"}],
           aliases=["RUTINI WINES"]),
        ac("winery-trapiche", "翠帝酒庄", "Trapiche", "region-mendoza",
           [("马尔贝克", "Malbec"), ("赤霞珠", "Cabernet Sauvignon"), ("西拉", "Syrah"), ("维欧尼", "Viognier"), ("品丽珠", "Cabernet Franc"), ("霞多丽", "Chardonnay")],
           "佩娜弗洛集团旗下、门多萨的阿根廷最大生产商之一（手册：130多年历史、出口80多个国家与地区）。手册特色页“found in 1983”与“130多年”矛盾，疑为版面误植（应为1883待核），本档只取“130多年”口径并标注冲突。",
           estates={"group": "Grupo Peñaflor", "history_note": "手册自述130多年历史；创立年字段存在内部矛盾，待核"},
           wines=[
             {"name_zh": "翠帝 Iscay 马尔贝克–品丽珠", "name_en": "Trapiche Iscay Malbec–Cabernet Franc", "appellation": "Mendoza", "type": "干红 · 14.5%（手册页）", "grapes": "马尔贝克、品丽珠"},
             {"name_zh": "翠帝徽章马尔贝克", "name_en": "Trapiche Broquel Malbec", "appellation": "Mendoza", "type": "干红 · 14%（手册页）", "grapes": "马尔贝克"},
             {"name_zh": "翠帝金牌马尔贝克", "name_en": "Trapiche Medalla Malbec", "appellation": "Mendoza", "type": "干红 · 14%（手册页）", "grapes": "马尔贝克"},
             {"name_zh": "翠帝 Iscay 西拉–维欧尼", "name_en": "Trapiche Iscay Syrah–Viognier", "appellation": "Mendoza", "type": "干红 · 14.8%（手册页）", "grapes": "西拉、维欧尼"},
           ], aliases=["TRAPICHE"]),
    ]


def main() -> int:
    entities = ENTITIES + arg_wineries()
    if TARGET.exists():
        old = json.loads(TARGET.read_text(encoding="utf-8"))
        keep = [e for e in old.get("entities", []) if e["id"] not in {x["id"] for x in entities}]
        entities = keep + entities
    TARGET.write_text(json.dumps({"description": "BetterWine decomposed winery profiles (pending). Prices/contacts excluded.",
                                  "entities": entities}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {TARGET.relative_to(ROOT)}: {len(entities)} wineries")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
