#!/usr/bin/env python3
"""Wave 7 appellations + BetterWine masterclass patches on existing regions.

New entities (appellations-w7.json): San Juan region, Pedernal Valley,
Pantelleria, Saulheim, Côtes du Roussillon Villages, Grès de Montpellier,
Saint-Drézéry. All centroids manual-approx; all status pending.

Patches (attributes.masterclass, figures labelled with source vintage):
region-rioja, region-ribera-del-duero, region-rueda, country-argentina,
region-ningxia-helan, region-rheinhessen, region-niagara, country-us.
Source decks: Rioja 教材（85p)+线上课， 西班牙杜埃罗/卢埃达讲座（36p),
阿根廷峰会手册（16p), 贺兰山品鉴之旅（17p), Thörle 单页， Vineland 画册，
AAVA 海报 + California Sustainable Winegrowing brochure.
Run: python3 scripts/add_betterwine_regions.py
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SEED = ROOT / "data" / "seed"
W7 = SEED / "appellations-w7.json"


def ent(etype, eid, zh, en, parents, centroid, csrc, wiki, size, terroir, grapes, summary, qualifier, notes):
    return {
        "entity_type": etype, "id": eid,
        "name": {"zh": zh, "en": en, "aliases": []},
        "parent_ids": parents, "related_ids": [],
        "attributes": {
            "centroid": centroid, "centroid_source": csrc, "wiki_title": wiki,
            "size_class": size, "terroir": terroir,
            "grapes": [{"zh": z, "en": e} for z, e in grapes],
            "classification": {"summary": summary, "qualifier": qualifier},
        },
        "verification_status": "pending", "source_ids": ["src-wikidata"],
        "license_status": "open", "updated_at": "2026-12-16T00:00:00Z",
        "notes": notes,
    }


W7_ENTITIES = [
    ent("region", "region-california", "加利福尼亚", "California", ["country-us"],
        [-119.42, 37.18], "manual-approx (California geographic centre)", "California wine", "L",
        {"climate": "沿海地中海性至内陆河谷大陆性，纬度与海拔/海风调节显著（海报组群框架，逐AVA待核）", "soil": "花岗岩、沉积与火山来源多样（泛述，逐区待核）", "terrain": "海岸山脉—中央河谷—内陆山地纵深", "human": "AVA 体系覆盖南北多组群（海报编号列示）；可持续种植体系见下方素材段"},
        [("赤霞珠", "Cabernet Sauvignon"), ("梅洛", "Merlot"), ("黑皮诺", "Pinot Noir"), ("霞多丽", "Chardonnay"), ("长相思", "Sauvignon Blanc")],
        "美国第一大葡萄酒州（通则框架）；本页以加州 AVA 海报组群为结构锚点", "逐 AVA 法定界定待 TTB/TTB 名录复核",
        "BetterWine 拆解：AAVAsPoste.pdf 海报 + California Sustainable Winegrowing brochure。国家层素材落位于本州页（country 实体无详情页，2026-12-16 修正）。"),
    ent("region", "region-san-juan", "圣胡安省", "San Juan", ["country-argentina"],
        [-68.85, -31.52], "manual-approx (San Juan city)", "San Juan Province, Argentina", "M",
        {"climate": "阿根廷西部安第斯山麓干旱区（手册库约产区叙事）", "soil": "冲积扇与山麓土（待逐区核）", "terrain": "圣胡安河谷至安第斯前麓", "human": "省级产区，下辖 Pedernal Valley 等 GI（峰会手册海拔表）"},
        [("西拉", "Syrah"), ("马尔贝克", "Malbec"), ("类比达", "Bonarda")],
        "阿根廷西部大产区之一（手册称库约产量居前）", "面积数据为峰会手册43/53英尺英亩口径混排，引用须标源",
        "BetterWine 拆解：2021 阿根廷葡萄酒峰会手册。"),
    ent("appellation", "appellation-pedernal-valley", "火石谷", "Pedernal Valley", ["region-san-juan"],
        [-69.05, -31.75], "manual-approx (Pedernal Valley)", "Pedernal Valley", "S",
        {"climate": "高海拔冷凉、大昼夜温差达20℃（手册）", "soil": "石灰质（钙质）土壤，4.8亿年石灰岩地质叙事（手册）", "terrain": "安第斯山麓高谷", "human": "新兴冷凉 GI，Salentein 旗下 Pyros 与黑莓酒庄均以此谷为核心（手册）"},
        [("西拉", "Syrah"), ("马尔贝克", "Malbec")],
        "GI（Geographic Indication），海拔1150–1400m（手册海拔表）", "新晋产区，法规细节待官方 GI 名录复核",
        "BetterWine 拆解：峰会手册 p3 海拔表 + p9/p11 酒庄页。"),
    ent("appellation", "appellation-pantelleria", "潘泰莱里亚", "Pantelleria", ["region-sicily"],
        [11.97, 36.78], "manual-approx (Pantelleria island)", "Pantelleria", "S",
        {"climate": "地中海岛屿强风干旱（PPT）", "soil": "干燥火山岩梯田（PPT）", "terrain": "火山岛梯田地块", "human": "低矮 alberello 藤蔓抗风栽培，被 PPT 称为 UNESCO 非遗可持续农业实践；晚期 Donnafugata 等酒庄单一种植园"},
        [("亚历山大麝香", "Muscat of Alexandria")],
        "DOC（状态待官方名录复核）；以亚历山大麝香（Zibibbo）干白与风干甜酒著称（通则框架）", "DOCG/DOC 状态与甜酒法规待核",
        "BetterWine 拆解：Donnafugata-资料中文.pptx p16-17。"),
    ent("appellation", "appellation-saulheim", "绍尔海姆村", "Saulheim", ["region-rheinhessen"],
        [8.18, 49.89], "manual-approx (Saulheim)", "Saulheim", "S",
        {"climate": "莱茵黑森西部丘陵南坡，Hölle 谷地小气候升温快且防风（单页）", "soil": "白垩-石灰岩为主混黏土壤土（单页）", "terrain": "两山夹峙南坡（Hölle）、西坡露天剧场（Schlossberg）、35%南坡（Probstey）", "human": "Thörle 等酒庄三特级园所在地；Probstey 13世纪见于修道院文献（单页）"},
        [("雷司令", "Riesling"), ("黑皮诺", "Spätburgunder"), ("施埃博", "Scheurebe"), ("霞多丽", "Chardonnay")],
        "村级法定产区（Ortswein 层级框架）；园级 Hölle/Probstey/Schlossberg 为特级园（Große Lage 框架待官方名录核）", "VDP/法定园级名录待复核；本页为村级锚点",
        "BetterWine 拆解：Thörle 15 张单页。"),
    ent("appellation", "appellation-cotes-du-roussillon-villages", "鲁西荣村庄", "Côtes du Roussillon Villages", ["region-languedoc"],
        [2.85, 42.75], "manual-approx (Roussillon piedmont)", "Côtes du Roussillon", "M",
        {"climate": "地中海炎热干燥，Tramontane 风（通则框架）", "soil": "页岩与石灰岩、砾石（通则框架）", "terrain": "罗讷河至比利牛斯山南法丘陵带，卡尼古峰地标（画册）", "human": "以干红与天然甜酒 VDN 双著称；卡尼古峰与地中海同框为产区视觉锚点（画册叙事）"},
        [("黑歌海娜", "Grenache Noir"), ("佳丽酿", "Carignan"), ("西拉", "Syrah")],
        "AOP（村庄级），Domaine Boudau 等家族酒庄所在", "村庄界定与克鲁名录待 INAO 复核",
        "BetterWine 拆解：法国宝豆酒庄.pdf。"),
    ent("appellation", "appellation-gres-de-montpellier", "蒙彼利埃砂岩", "Grès de Montpellier", ["region-languedoc"],
        [3.93, 43.68], "manual-approx (Montpellier)", "Grès de Montpellier", "S",
        {"climate": "地中海，Hérault 河谷至 Pic Saint-Loup 一带（画册）", "soil": "渐新世红色泥灰岩 + 高山硅质砾石冲积层，贫瘠多石（画册）", "terrain": "埃罗河谷至沿海的丘陵带", "human": "Val des Pins 约10公顷园位于蒙彼利埃西部（画册口径）"},
        [("西拉", "Syrah"), ("歌海娜", "Grenache")],
        "朗格多克 AOP 下地理命名（画册称小产区）", "法定层级（AOP 分区命名）待 INAO 复核",
        "BetterWine 拆解：VP酒庄.pdf p13。"),
    ent("appellation", "appellation-saint-drezery", "圣德泽伊", "Saint-Drézéry", ["region-languedoc"],
        [4.08, 43.73], "manual-approx (Saint-Drézéry)", "Saint-Drézéry", "S",
        {"climate": "海洋性微气候，黑山与塞文山庇护，夜凉、降雨低于朗格多克均值（画册）", "soil": "南向红土坡，表覆鹅卵石、砾岩与红泥灰岩（画册）", "terrain": "海拔70–160m 岗峦南向坡", "human": "Val des Pins 园在镇南（画册口径）"},
        [("西拉", "Syrah"), ("歌海娜", "Grenache")],
        "小产区克鲁（画册口径）", "法定克鲁状态待 INAO 复核",
        "BetterWine 拆解：VP酒庄.pdf p14。"),
]

PATCHES = {
    "region-rioja": {
        "source": "BetterWine 拆解：《里奥哈中文教材资料》（Rioja Wine Educator Program 中译本，85页）+《Rioja 线上课》（2022）",
        "stats": [
            {"label": "法定地位", "value": "1925 DO / 1991 西班牙首个 DOCa", "qualifier": "线上课口径"},
            {"label": "葡萄园面积", "value": "约65,000公顷", "qualifier": "线上课称西班牙带头产区，时点待官方复核"},
            {"label": "子产区", "value": "Rioja Alta / Alavesa / Baja 三区", "qualifier": "教材第三章；Alta 西部大西洋影响，Baja 东部地中海炎热"},
        ],
        "soils": [
            {"zone": "黏土-石灰岩土", "text": "黄褐色、有机质少而富石灰、排水一般；根系可达一米以下石质底土（教材 2.1）"},
            {"zone": "富铁黏土", "text": "深红褐色、厚实紧实；根生长慢，果香直接新鲜（教材 2.1）"},
            {"zone": "冲积土", "text": "Ebro 河边平原最主要土壤，约占 Baja 子区土壤50%（教材）"},
        ],
        "history_points": [
            "产区沿 Ebro 河上游分布，横跨三个自治区，与同名自治区不完全重合（教材）",
            "19世纪 Riscal 与 Murrieta 侯爵引入波尔多风格与橡木桶技术；法国根瘤蚜危机外溢需求间接促进里奥哈发展（线上课/教材叙事）",
            "陈年分级为产区传统：Crianza/Reserva/Gran Reserva 按桶陈+瓶陈年限（教材第三章，量化表见西班牙讲座）",
        ],
        "quality_control": "教材第四章：葡萄园/采收/酒窖三阶段质量管理 + 评定与装瓶后管理；酒庄类型分自产型/合作社/熟化商/批发商（教材）",
    },
    "region-ribera-del-duero": {
        "source": "BetterWine 拆解：《西班牙精品葡萄酒入门讲座：杜埃罗河岸 & 卢埃达》（北京 2021-03-09，36页）",
        "stats": [
            {"label": "葡萄园面积", "value": "23,640公顷", "qualifier": "讲座页口径（2021）"},
            {"label": "酒庄数量", "value": "300+", "qualifier": "讲座口径"},
            {"label": "海拔", "value": "最高达1,100m", "qualifier": "讲座口径"},
            {"label": "年降雨/日照", "value": "400–600mm / 超2,200小时", "qualifier": "讲座口径；夏季可达40℃、冬季严寒为大陆性气候定性"},
        ],
        "soils": [
            {"zone": "第三纪沉积基底", "text": "广阔古老基底，部分第三纪沉积；无定形泥砂土/黏土层间夹石灰岩与泥灰岩，有时含钙质结核（讲座土壤段）"},
        ],
        "history_points": [
            "Vaccea de Pintia（佩尼亚费尔一带）遗迹显示公元前5世纪已有葡萄酒贸易（讲座叙事）",
            "12世纪克鲁尼（勃艮第）僧侣定居 Valbuena 并开始酿酒；1295年女王批准 Roa 首个葡萄种植园收获法规（讲座）",
            "地下酒窖传统：Aranda de Duero、Peñafiel、Sotillo de la Ribera 等主镇地下酒窖群（讲座）",
            "地方丹魄称 Tinto Fino / Tinta del País：皮厚早熟，成于短生长季与极端气候（讲座品种段）",
        ],
    },
    "region-rueda": {
        "source": "BetterWine 拆解：《西班牙精品葡萄酒入门讲座：杜埃罗河岸 & 卢埃达》（北京 2021-03-09）",
        "stats": [
            {"label": "葡萄园面积", "value": "18,125公顷", "qualifier": "讲座口径（2021）"},
            {"label": "酒庄数量", "value": "73家", "qualifier": "讲座口径"},
            {"label": "海拔/降雨/日照", "value": "700–800m / 300–500mm / 约2,600小时", "qualifier": "讲座口径"},
        ],
        "soils": [
            {"zone": "杜埃罗冲积平原", "text": "鹅卵石、沙质石灰岩，山丘顶部混有石灰石；位于大西洋风高原（讲座土壤段）"},
        ],
        "history_points": [
            "Verdejo 在卢埃达种植逾十几个世纪（讲座口径）；冬季长冷、春季晚霜、夏季炎热干燥为大陆性定性",
            "现代风格为保护性酿造的轻酒体高酸蜜瓜桃子型白葡萄酒，与长相思混酿亦常见（讲座品种段）",
        ],
    },
    "region-mendoza": {
        "source": "BetterWine 拆解：《2021 阿根廷葡萄酒商业峰会手册》（16页，含51条全国 GI 海拔表；门多萨为表内核心省份组）",
        "stats": [
            {"label": "GI/IG 海拔带", "value": "全表51条", "qualifier": "峰会手册 p3 地图页（2021）"},
            {"label": "海拔跨度", "value": "4m（Río Negro 下游）至 3,329m（Humahuaca）", "qualifier": "手册表内极值"},
            {"label": "门多萨份额", "value": "约占全国产量80%", "qualifier": "手册产区页口径"},
        ],
        "soils": [
            {"zone": "Humahuaca（Jujuy）", "text": "海拔 2,720–3,329m"},
            {"zone": "Cachi（Salta）", "text": "海拔 2,320–3,111m"},
            {"zone": "Cafayate（Salta）", "text": "海拔 1,550–2,020m；卡尔查基山谷"},
            {"zone": "San Carlos（Salta）", "text": "海拔 1,530–1,905m"},
            {"zone": "Tinogasta（Catamarca）", "text": "海拔 1,110–2,050m"},
            {"zone": "Famatina（La Rioja）", "text": "海拔 1,375–1,850m"},
            {"zone": "Pedernal（San Juan）", "text": "海拔 1,150–1,400m；石灰质冷凉谷"},
            {"zone": "Calingasta（San Juan）", "text": "海拔 1,350–1,730m"},
            {"zone": "Jáchal（San Juan）", "text": "海拔 950–1,210m"},
            {"zone": "Uco Valley（Mendoza）", "text": "海拔 860–1,610m；含 Tupungato（Gualtallary 等）、Tunuyán（Los Chacayes 等）、San Carlos（La Consulta、Paraje Altamira 等）"},
            {"zone": "Luján de Cuyo（Mendoza）", "text": "海拔 590–670m；含 Agrelo、Perdriel、Las Compuertas 等地块"},
            {"zone": "South Mendoza（San Rafael / General Alvear）", "text": "海拔 430–885m"},
            {"zone": "Río Negro Upper Valley", "text": "海拔 180–265m"},
            {"zone": "Río Negro Lower Valley", "text": "海拔 4–16m（全表最低）"},
            {"zone": "Comarca Andina Paralelo 42（Chubut）", "text": "海拔 200–270m"},
            {"zone": "Médanos（Buenos Aires）", "text": "海拔 30–34m"},
        ],
        "history_points": [
            "手册将阿根廷分北部（高海拔3000–10000英尺叙事）、库约（“沙漠之地”，2300–5500英尺）、巴塔哥尼亚（世界最南端葡萄园叙事）三大板块",
            "Torrontés Riojano 被手册称为萨尔塔风土最佳表达之一（修辞口径）",
        ],
    },
    "region-ningxia-helan": {
        "source": "BetterWine 拆解：《贺兰山东麓产区品鉴之旅》（17页文旅手册）",
        "stats": [
            {"label": "列级酒庄名录（手册路线）", "value": "西夏王玉泉 / 长和翡翠 / 长城天赋 / 志辉原石 / 迦南美地 / 银色高地 / 美贺 / 立兰", "qualifier": "文旅手册路线口径，非官方评级名录"},
            {"label": "纬度叙事", "value": "北纬38°", "qualifier": "手册封面口径"},
        ],
        "history_points": [
            "路线串联：镇北堡西部影城、西夏陵、水洞沟、漫葡小镇、闽宁镇红酒一条街等精华景点 + 列级酒庄庄主解读工艺（手册）",
            "本库已建档的银色高地、西夏王等酒庄与该名录重叠，新增名录酒庄待逐家建档复核",
        ],
    },
    "region-rheinhessen": {
        "source": "BetterWine 拆解：Thörle 酒庄15张酒款单页（Saulheim 三特级园）",
        "stats": [
            {"label": "样本特级园", "value": "Hölle / Schlossberg / Probstey（均在绍尔海姆）", "qualifier": "单页口径；法定名录待核"},
        ],
        "soils": [
            {"zone": "Hölle 地狱园", "text": "村西两山之间南坡，150–225m；山谷小气候升温快、防风；白垩质石灰石含量全村最高，混黏土壤土（单页）"},
            {"zone": "Schlossberg 城堡山园", "text": "西向斜坡如露天剧场临河，170–230m；重黏土夹铁氧化物与石灰石（单页）"},
            {"zone": "Probstey 预言园", "text": "迎风向南斜坡坡度达35%，微气候温暖；黄沙与石灰岩土（单页）"},
        ],
    },
    "region-niagara": {
        "source": "BetterWine 拆解：加拿大威兰德酒庄画册（21页扫描件，p2/p4 转图识别）",
        "stats": [
            {"label": "VQA 体系（画册）", "value": "安大略3个DVA：尼亚加拉半岛、皮利岛、伊利湖北岸；BC 4个：Okanagan、Similkameen、Fraser、温哥华岛", "qualifier": "画册口径，法定区划待 VQA 官方复核"},
        ],
        "soils": [
            {"zone": "湖效与断崖庇护带", "text": "半岛北部依安大略湖，冬季湖效缓和严寒；尼亚加拉断崖（约三百英尺高差叙事）与湖风往返形成气流圈，北部独特别适合冰酒酿造（画册）"},
        ],
        "quality_control": "画册：VQA 认证要求100%安大略葡萄、LCBO 糖分与成熟度审核、禁加水、须酒标年度标注（气泡酒除外）等（画册口径，待官方规则复核）",
    },
    "region-california": {
        "source": "BetterWine 拆解：AAVAsPoste.pdf（加州 AVA 海报，1页）+ California Sustainable Winegrowing Program brochure（Wine Institute, 2013）+ TopReasonsCAWinesEco2020",
        "stats": [
            {"label": "加州 AVA 海报结构", "value": "按地理组群编号列示（Far North / Central Coast / Inland Valleys 等）", "qualifier": "海报单页，编号至百位以上；现行 AVA 名录待 TTB 复核"},
        ],
        "soils": [
            {"zone": "Napa Valley 组群", "text": "海报以 Napa Valley 为母项列 Atlas Peak 等子 AVA（27–42 编号段）"},
            {"zone": "北海岸组群", "text": "Mendocino Ridge、Pine Mountain-Cloverdale Peak、Potter Valley、Redwood Valley、Yorkville Highlands 等（海报）"},
            {"zone": "中央海岸组群", "text": "Livermore Valley、San Francisco Bay 等（海报）"},
            {"zone": "内陆河谷组群", "text": "Sacramento 一带 Alta Mesa、Borden Ranch 等（海报）"},
        ],
        "history_points": [
            "California Sustainable Winegrowing：可持续为环境友好、社会公平、经济可行的综合实践集合（Wine Institute brochure 口径）",
            "Certified Sustainable 为第三方年度验证（2020 Eco 单页口径）；有益昆虫、绵羊除草等为手册举例实践",
        ],
    },
}

GALLERIES = {
    "region-ribera-del-duero": [
        {"src": "/assets/duero-rueda/slide23-0-image29.jpg", "caption": "杜埃罗河岸气候与土壤（讲座PPT）"},
        {"src": "/assets/duero-rueda/slide22-0-image4.jpg", "caption": "杜埃罗河岸产区信息页影像（讲座PPT）"},
    ],
    "region-rueda": [
        {"src": "/assets/duero-rueda/slide18-0-image20.jpg", "caption": "卢埃达气候与土壤（讲座PPT）"},
        {"src": "/assets/duero-rueda/slide17-0-image3.jpg", "caption": "卢埃达产区信息页影像（讲座PPT）"},
    ],
}


def write_w7() -> int:
    if W7.exists():
        old = json.loads(W7.read_text(encoding="utf-8"))
        ids = {e["id"] for e in W7_ENTITIES}
        merged = [e for e in old.get("entities", []) if e["id"] not in ids] + W7_ENTITIES
    else:
        merged = W7_ENTITIES
    W7.write_text(json.dumps({"description": "Wave 7 from BetterWine decomposition (pending).",
                              "entities": merged}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {W7.relative_to(ROOT)}: {len(merged)} entities")
    return 0


def patch_regions() -> int:
    patched = []
    for path in sorted(SEED.glob("*.json")):
        if path.name in ("images.json", "grape-images.json", "betterwine-media.json"):
            continue
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            continue
        if "entities" not in data:
            continue
        changed = False
        for e in data["entities"]:
            if e["id"] in ("country-argentina", "country-us"):
                # country entities have no detail page; patches moved to region pages
                (e.get("attributes") or {}).pop("masterclass", None)
                changed = True
            if e["id"] in PATCHES:
                e.setdefault("attributes", {})["masterclass"] = PATCHES[e["id"]]
                patched.append(e["id"])
                changed = True
            if e["id"] in GALLERIES:
                e.setdefault("attributes", {})["gallery"] = GALLERIES[e["id"]]
                changed = True
        if changed:
            path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            print(f"patched in {path.name}")
    missing = set(PATCHES) - set(patched)
    if missing:
        print("MISSING patch targets:", missing)
    return 0 if not missing else 1


def main() -> int:
    rc1 = write_w7()
    rc2 = patch_regions()
    return rc1 or rc2


if __name__ == "__main__":
    raise SystemExit(main())
