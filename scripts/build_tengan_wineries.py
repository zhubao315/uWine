#!/usr/bin/env python3
"""Build data/seed/wineries-germany-tengan.json — 7 German wineries decomposed from the
Zhengzhou Teng'an product introduction (郑州腾安《葡萄酒产品介绍》, updated 2025-03).

Provenance rules (per BetterWine disposition manifest):
- Every fact comes from the user-provided importer document; nothing is added from memory.
- Brand/importer self-reported figures (founding years, hectares, awards, scores) stay
  verification_status=pending and are labeled 自述 in the rendered text.
- Centroids are region-level manual approximations derived from existing wikidata-verified
  region centroids (established practice), always flagged pending geocode — never fabricated
  town coordinates.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "seed" / "wineries-germany-tengan.json"

WINES_SOURCE = ("酒款信息整理自郑州腾安《葡萄酒产品介绍》（2025年3月更新）；"
                "工艺、风味与理化数据为进口商/品牌方自述口径，待官方酒款页复核。")
PROFILE_NOTE = ("郑州腾安《葡萄酒产品介绍》（2025年3月更新）拆解；家族史/公顷数/奖项/评分"
                "均为进口商或品牌自述口径，待官方资料复核。")

# Region centroids already wikidata-verified in seed data (do not invent new ones).
REGION_CENTROIDS = {
    "region-rheinhessen": [8.2736, 49.9994],
    "region-pfalz": [8.15, 49.35],
    "region-franken": [10.865, 49.816],
    "region-wurttemberg": [9.18, 48.7775],
    "region-rheingau": [8.24, 50.0825],
}


def winery(wid, zh, en, aliases, region_id, town, grapes, estates, wines, notes):
    c = REGION_CENTROIDS[region_id]
    csrc = f"manual-approx ({region_id} centroid; 城镇 {town} 据源文档，待 geocode)"
    return {
        "entity_type": "winery",
        "id": wid,
        "name": {"zh": zh, "en": en, "aliases": aliases},
        "parent_ids": [region_id],
        "related_ids": [],
        "attributes": {
            "centroid": list(c),
            "centroid_source": csrc,
            "size_class": "S",
            "grapes": grapes,
            "verification": {
                "coordinates": {"status": "unverified", "source": csrc, "evidence": None},
                "profile": {"status": "pending", "note": PROFILE_NOTE},
            },
            "estates": estates,
            "wines_source": WINES_SOURCE,
            "wines": wines,
        },
        "verification_status": "pending",
        "source_ids": ["src-user-docs"],
        "license_status": "restricted",
        "updated_at": "2026-12-16T00:00:00Z",
        "notes": notes,
    }


def g(zh, en):
    return {"zh": zh, "en": en}


ENTITIES = []

# ---------------------------------------------------------------- 1. Erbeldinger
ENTITIES.append(winery(
    "winery-erbeldinger", "爱丁格酒庄", "Weingut Erbeldinger", ["Erbeldinger"],
    "region-rheinhessen", "伯希姆 Bechtheim",
    [g("雷司令", "Riesling"), g("白皮诺", "Weißburgunder"), g("琼瑶浆", "Gewürztraminer"),
     g("黑皮诺", "Spätburgunder"), g("丹菲特", "Dornfelder"), g("西万尼", "Silvaner")],
    {
        "位置": "莱茵黑森南部「千山之地」（Hügelland）的伯希姆（Bechtheim）村；家族酒庄，肥沃黄壤土，尽可能接近自然的种植方式。雷司令为当地代表品种。",
        "历史与荣誉（自述）": ("资料方自述：DLG 联邦葡萄酒奖排名前 100 位生产商中排名第 7；2024 Great Wine Capitals "
                          "葡萄酒旅游可持续发展卓越奖；2023 Rieslaner Auslese 入选 DLG 60 大德国葡萄酒；2022 莱茵黑森州"
                          "葡萄酒奖获国家荣誉奖与 25 枚金牌；部分酒款不经过滤、本土酵母自然发酵，强调 20–30 年陈年潜力。"),
    },
    [
        {"name_zh": "雷司令干型", "name_en": "Riesling trocken", "appellation": "Bechtheim, Rheinhessen",
         "type": "德国优质葡萄酒（g.T.）· 干型", "grapes": "雷司令",
         "specs": "残糖 2.8 g/L · 总酸 7.4 g/L",
         "aroma": "白色花香、柠檬、苹果，伴桃/杏与热带水果气息。",
         "palate": "结构强劲、酒体饱满，矿物感突出。",
         "serving_temp": "8–10°C", "alcohol": "12.5%vol",
         "pairing": "鱼与海鲜、寿司、小牛肉、家禽、清蒸蔬菜。",
         "awards": "国家葡萄酒大奖赛金奖、DLG 联邦葡萄酒奖金奖；入选 2023 中国 TOP20 最佳性价比德国雷司令榜单、2024 法兰克福最佳雷司令酒款（均为自述）"},
        {"name_zh": "白皮诺", "name_en": "Weißburgunder", "appellation": "Bechtheim, Rheinhessen",
         "type": "德国优质葡萄酒 · 干型", "grapes": "白皮诺",
         "specs": "残糖 5.5 g/L · 总酸 6.3 g/L",
         "aroma": "浅金色、明亮清澈；黄色水果与杏仁香气。DLG 评审组：「黄绿色酒体；木瓜与杨桃的干净香气；口感呈现爽利的酸度与优雅的果香」。",
         "palate": "柔和而有深度与力度。",
         "alcohol": "12.5%vol",
         "pairing": "奶油酱汁、芦笋、烤肉、浅色肉类。",
         "awards": "国家葡萄酒大奖赛金奖、DLG 联邦葡萄酒奖金奖；入选 2023 中国 TOP50 德国葡萄酒榜单（自述）"},
        {"name_zh": "琼瑶浆迟摘（甜）", "name_en": "Gewürztraminer Spätlese", "appellation": "Bechtheim, Rheinhessen",
         "type": "德国高级优质葡萄酒 · 迟摘（甜型）", "grapes": "琼瑶浆",
         "specs": "残糖 94.8 g/L · 总酸 5.7 g/L",
         "aroma": "玫瑰、荔枝、蜂蜜；果味浓郁溢出花香。琼瑶浆在伯希姆的种植历史悠久。",
         "palate": "甜酸平衡，鼻尖是新鲜玫瑰花瓣，收尾有香茅与栀子花干净香气并带一丝矿物感；备受欢迎的甜酒之一。",
         "alcohol": "9.0%vol",
         "pairing": "甜点或奶酪。",
         "awards": "德国国家葡萄酒大奖赛金奖、德国高级优质葡萄酒-迟摘（自述）"},
        {"name_zh": "雷司令（未过滤·自然发酵）", "name_en": "Riesling (unfiltered, native ferment)", "appellation": "Bechtheim, Rheinhessen",
         "type": "德国优质葡萄酒 · 干型", "grapes": "雷司令",
         "specs": "残糖 1.9 g/L · 总酸 5.3 g/L",
         "winemaking": "不经过滤、本土酵母带皮自然发酵；葡萄来自海拔约 200 米的黏土-泥灰岩与黄色黏壤土地块。",
         "aroma": "多汁饱满，成熟矿物、新鲜桃子、花香与香料。",
         "palate": "陈年潜力巨大——资料方称 20–30 年后仍美味。",
         "serving_temp": "10–12°C，饮用前开瓶 2 小时", "alcohol": "13.0%vol",
         "awards": "国家葡萄酒大奖赛金奖、DLG 联邦葡萄酒奖金奖；入选 2022 中国 TOP50 德国葡萄酒榜单、2022 IGC 银奖（自述）"},
        {"name_zh": "Hasensprung 白皮诺 2019", "name_en": "Hasensprung Weißburgunder 2019", "appellation": "Bechtheim, Rheinhessen",
         "type": "德国优质葡萄酒 · 干型", "grapes": "白皮诺",
         "specs": "残糖 1.4 g/L · 总酸 6.7 g/L",
         "winemaking": "橡木桶陈酿，不经过滤。",
         "aroma": "浓郁多层次果味，伴焦糖与坚果香气。",
         "palate": "细腻奶油感与饱满度；资料方称适合长期收藏（20–30 年后依然出色）。",
         "serving_temp": "10–12°C，饮用前开瓶 2 小时", "alcohol": "13.0%vol",
         "pairing": "丰盛菜肴、火锅、烤肉、烤面包，尤其蘑菇与奶油酱汁类。",
         "awards": "莱茵黑森葡萄酒竞赛金奖；入选 2020 中国 TOP50 德国葡萄酒榜单；Lagencup Weiß 2023 93 分（自述）"},
        {"name_zh": "Gundheimer Sonnenberg 黑皮诺", "name_en": "Gundheimer Sonnenberg Spätburgunder", "appellation": "Rheinhessen · Sonnenberg 单一园",
         "type": "德国优质葡萄酒 · 干型（单一园）", "grapes": "黑皮诺",
         "specs": "残糖 0.5 g/L · 总酸 5.7 g/L",
         "winemaking": "只取最优果实，500 升大橡木桶陈酿 30 个月——酒庄最好的干红。",
         "aroma": "宝石般红色；森林浆果、黑醋栗、樱桃伴烘烤气息、胡椒与香草。",
         "palate": "单宁结构柔和却具力度，酒体强劲、收尾长，陈年潜力大；建议提前 2–3 小时开瓶。",
         "alcohol": "14.0%vol",
         "pairing": "牛肉与丰盛肉类菜肴。",
         "awards": "德国国家葡萄酒大奖赛金奖、DLG 联邦葡萄酒奖金奖；Meininger's Rotweinpreis 2019 88 分（Platz Sieger Wein 2019）；入选 2022 中国 TOP10 最佳德国黑皮诺、2022 IGC 金奖（自述）"},
        {"name_zh": "丹菲特红葡萄汁（无酒精）", "name_en": "Dornfelder red grape juice (non-alcoholic)", "appellation": "Rheinhessen · 0.74L",
         "type": "无酒精葡萄汁", "grapes": "丹菲特",
         "specs": "糖 17.5 g/L",
         "winemaking": "100% 葡萄汁、无添加；巴氏杀菌 + 真空无菌灌装；全程绿色种植工艺。",
         "aroma": "优雅葡萄香气，樱桃与黑莓黑色水果气息。",
         "palate": "新鲜压榨葡萄汁，甜而清爽，口感干净甜而不腻、饱满。",
         "serving_temp": "6–8°C 冰镇", "alcohol": "0.0%vol"},
        {"name_zh": "西万尼白葡萄汁（无酒精）", "name_en": "Silvaner white grape juice (non-alcoholic)", "appellation": "Rheinhessen · 0.74L",
         "type": "无酒精葡萄汁", "grapes": "西万尼",
         "specs": "糖 16.5 g/L",
         "winemaking": "100% 葡萄汁、无添加；巴氏杀菌 + 真空无菌灌装；全程绿色种植工艺。",
         "aroma": "浓郁柑橘类水果香气。",
         "palate": "清爽甘甜，甜酸平衡。",
         "serving_temp": "6–8°C 冰镇", "alcohol": "0.0%vol"},
    ],
    "莱茵黑森伯希姆家族酒庄；千山之地黄壤土；不过滤/自然发酵路线与 20–30 年陈年主张（自述）；8 款酒建档（含 2 款无酒精葡萄汁）。",
))

# ---------------------------------------------------------------- 2. Turmglück
ENTITIES.append(winery(
    "winery-turmglueck", "云堡酒庄", "Weingut Turmglück", ["Turmglück"],
    "region-rheinhessen", "尼尔施泰因/施瓦布斯堡 Nierstein·Schwabsburg（Roter Hang）",
    [g("雷司令", "Riesling"), g("巴库斯", "Bacchus"), g("舍贝尔", "Scheurebe"), g("黑皮诺", "Spätburgunder")],
    {
        "位置": ("莱茵黑森独特的 Roter Hang（红坡）产区；大部分葡萄来自尼尔施泰因（Nierstein）与施瓦布斯堡"
               "（Schwabsburg）葡萄园，受莱茵河气候影响，酒款矿物感与新鲜度突出。"),
        "历史": ("家族葡萄栽培传统逾 300 年；2021 年 Stefan 与 Carolin Huff 建立自有酒庄，Stefan 专注葡萄园的"
               "自然可持续工作——一家以创新、独特、简单酒款为理念的年轻酒庄。"),
        "风格": "清晨低温采收、不锈钢罐轻压发酵为主；「施瓦布斯堡是这片土地的重要象征，也是 Turmglück 故事的开始」。",
    },
    [
        {"name_zh": "雷司令", "name_en": "Riesling", "appellation": "Rheinhessen",
         "type": "德国优质葡萄酒 · 干型", "grapes": "雷司令",
         "specs": "残糖 9.3 g/L · 总酸 9.1 g/L",
         "winemaking": "清晨低温采收，不锈钢罐轻压发酵。",
         "aroma": "脆爽青苹果、细腻柠檬花与一丝田园桃。",
         "palate": "新鲜酸度在舌尖跳跃，多汁矿物质感，优雅张力。",
         "serving_temp": "8–10°C", "alcohol": "11.0%vol",
         "pairing": "轻熏制食物、鱼类，尤其寿司。"},
        {"name_zh": "雷司令（珍藏）", "name_en": "Riesling (selection)", "appellation": "Rheinhessen",
         "type": "德国高级优质葡萄酒 · 珍藏（源文档口径）", "grapes": "雷司令",
         "specs": "残糖 25.9 g/L · 总酸 7.1 g/L",
         "winemaking": "手工采收；清晨低温采收、不锈钢罐轻压发酵。",
         "aroma": "淡燧石色；成熟黄色核果风味伴优雅新鲜感。",
         "palate": "爽利辛香（清新香料味）与细腻矿物。",
         "serving_temp": "8–10°C", "alcohol": "10.0%vol"},
        {"name_zh": "巴库斯×舍贝尔混酿", "name_en": "Bacchus × Scheurebe blend", "appellation": "Rheinhessen",
         "type": "半甜型混酿", "grapes": "巴库斯、舍贝尔",
         "specs": "残糖 14.7 g/L · 总酸 5.8 g/L",
         "winemaking": "不锈钢罐低温发酵，降温中止发酵以保留目标残糖。",
         "aroma": "绚丽玫瑰、优雅柠檬花、新鲜草本与柑橘；酒体轻而香气浓郁。",
         "palate": "细腻甜度，清新轻盈——适合户外野餐轻食小吃的「露台酒」。",
         "serving_temp": "8–10°C", "alcohol": "11.5%vol"},
        {"name_zh": "黑皮诺", "name_en": "Spätburgunder", "appellation": "Rheinhessen",
         "type": "德国优质葡萄酒 · 干型", "grapes": "黑皮诺",
         "specs": "残糖 4.5 g/L · 总酸 5.2 g/L",
         "winemaking": "低温浸渍数天萃取果皮红色素，发酵后于大橡木桶陈约 9 个月。",
         "aroma": "杯中浓郁清澈的宝石红；黑胡椒、成熟浆果与淡淡甜樱桃的优雅香气。",
         "palate": "结构与果味平衡，长度优雅、单宁相对较低。",
         "alcohol": "13.0%vol",
         "pairing": "轻食披萨或果酱意面、熏肠或短烤肉类。"},
        {"name_zh": "雷司令（红坡）", "name_en": "Riesling (Roter Hang)", "appellation": "Roter Hang, Rheinhessen",
         "type": "德国优质葡萄酒 · 干型", "grapes": "雷司令",
         "specs": "残糖 5.0 g/L · 总酸 7.4 g/L",
         "winemaking": "手工精选葡萄；清晨低温采收、轻压、桶中自然发酵。",
         "aroma": "黄色水果与桃子香气，Roter Hang 独特矿物感。",
         "palate": "优雅新鲜；资料方称瓶陈多年后亦适合配烤鹅与酸菜。",
         "serving_temp": "8–10°C", "alcohol": "12.0%vol",
         "pairing": "海鲜、鱼、白肉。"},
        {"name_zh": "施瓦布斯堡雷司令", "name_en": "Schwabsburg Riesling", "appellation": "Nierstein–Schwabsburg, Roter Hang",
         "type": "德国优质葡萄酒 · 干型", "grapes": "雷司令",
         "specs": "残糖 7.3 g/L · 总酸 7.6 g/L",
         "winemaking": "清晨低温手工采收、轻压、桶中自然发酵。",
         "aroma": "精致芒果、桃与鲜瓜香气。",
         "palate": "多汁咸鲜，果酸与独特矿物平衡得很好，收尾长。",
         "serving_temp": "8–10°C", "alcohol": "12.0%vol",
         "pairing": "鱼与海鲜、芦笋、烤牛排。"},
    ],
    "莱茵黑森红坡年轻酒庄（2021 年创立，家族种植传统逾 300 年·自述）；Nierstein/Schwabsburg 葡萄园；6 款酒建档。",
))

# ---------------------------------------------------------------- 3. Eugen Müller
ENTITIES.append(winery(
    "winery-eugen-mueller", "奥根米勒酒庄", "Weingut Eugen Müller", ["Eugen Müller"],
    "region-pfalz", "福斯特 Forst（普法尔茨）",
    [g("雷司令", "Riesling"), g("白皮诺", "Weißburgunder"), g("长相思", "Sauvignon Blanc")],
    {
        "位置": ("法尔兹北部核心村庄福斯特（Forst），被认为拥有普法尔茨最好的葡萄园；受控环保葡萄栽培指南——"
               "机械化种植、环保作物保护、采收时颗粒精选。"),
        "历史": ("起源可追溯至 1767 年的制桶厂，1935 年建酒庄；第三代 Christine 与 Stephan Müller 经营"
               "（Stephan 2001 年于盖森海姆学习葡萄栽培与酿酒学后接管）。"),
        "顶级园": ("福斯特五大顶级园：Kirchenstück 教堂园 / Ungeheuer 麒麟园 / Jesuitengarten 耶稣园 / "
                "Pechstein 佩希斯坦 / Freundstück；火山岩、石灰岩、玄武岩三系土壤。"),
        "风格": "不锈钢罐与木桶缓慢低温发酵陈酿。",
    },
    [
        {"name_zh": "BASALT 雷司令", "name_en": "BASALT Riesling", "appellation": "Forst, Pfalz",
         "type": "德国优质葡萄酒 · 干型", "grapes": "雷司令",
         "specs": "残糖 8.1 g/L · 总酸 8.2 g/L",
         "winemaking": "来自福斯特 Musenhang、Pechstein 与 Ungeheuer 园首批成熟手工采收葡萄；沙壤土与黏土夹玄武岩与石灰岩。",
         "aroma": "新鲜矿物柑橘香气主导，伴一丝菠萝与杏。",
         "palate": "果味活泼脆爽，细腻精致的果酸。",
         "serving_temp": "8–10°C", "alcohol": "12.5%vol",
         "pairing": "轻食与各类沙拉。"},
        {"name_zh": "Vom Basalt 雷司令（珍藏）", "name_en": "Vom Basalt Riesling", "appellation": "Forst, Pfalz",
         "type": "德国高级优质葡萄酒 · 珍藏（源文档口径）", "grapes": "雷司令",
         "specs": "残糖 36.8 g/L · 总酸 7.9 g/L",
         "winemaking": "Musenhang/Pechstein/Ungeheuer 园精选完全成熟葡萄；沙壤土与黏土夹玄武岩与石灰岩。",
         "aroma": "新鲜柑橘与百香果香气。",
         "palate": "优雅果酸与新鲜天然果甜相衬，矿物感强、果味基底浓郁。",
         "serving_temp": "8–10°C", "alcohol": "10.5%vol",
         "pairing": "亚洲菜与甜点。"},
        {"name_zh": "Pechsteinkopf 雷司令单一园", "name_en": "Pechsteinkopf Riesling", "appellation": "Forst, Pfalz · 单一园",
         "type": "德国优质葡萄酒 · 单一园", "grapes": "雷司令",
         "specs": "残糖 14.1 g/L · 总酸 8.0 g/L",
         "winemaking": "酒庄覆盖 21 公顷（福斯特四大顶级园中面积第二），以 Pechsteinkopf 命名；深色玄武岩、黏土中玄武岩比例最高的地块。",
         "aroma": "异域风味与矿物互补，果香浓郁。",
         "palate": "口感柔和，优雅酸度结构结合天然残糖，果味突出、矿物感丰富。",
         "serving_temp": "8–10°C", "alcohol": "12%vol",
         "pairing": "亚洲菜，亦配清淡家禽与蔬菜菜肴。"},
        {"name_zh": "白皮诺", "name_en": "Weißburgunder", "appellation": "Forst, Pfalz",
         "type": "德国优质葡萄酒 · 干型", "grapes": "白皮诺",
         "specs": "残糖 6.1 g/L · 总酸 6.7 g/L",
         "aroma": "优雅苹果与菠萝香气、丰富花香。",
         "palate": "中等至饱满酒体；较低葡萄酸度伴细微香草气息与天然果糖，口感新鲜脆爽；柑橘/苹果/李子/ muskmelon 风味，收尾矿物气息。（白皮诺为pinot家族白色变异，源文档称起源无法直接确定。）",
         "serving_temp": "8–10°C", "alcohol": "12.5%vol"},
        {"name_zh": "长相思", "name_en": "Sauvignon Blanc", "appellation": "Forst, Pfalz",
         "type": "德国优质葡萄酒 · 干型", "grapes": "长相思",
         "specs": "残糖 7.0 g/L · 总酸 7.9 g/L",
         "aroma": "绿色水果/柑橘/草本主导：青苹果、柑橘、芦笋与接骨木花；香气奔放、果味活泼纯净。",
         "palate": "高酸芳香品种，酒体浓郁香氛、酸度明确、口感脆爽。",
         "serving_temp": "8–10°C", "alcohol": "12.5%vol",
         "pairing": "美味意面与精致烟熏三文鱼。"},
        {"name_zh": "Ungeheuer 麒麟园雷司令 GG", "name_en": "Ungeheuer Riesling GG", "appellation": "Forst, Pfalz · Ungeheuer 特级园",
         "type": "德国高级优质葡萄酒 · 特级园（GG）", "grapes": "雷司令",
         "specs": "残糖 5.0 g/L · 总酸 7.4 g/L",
         "winemaking": ("Ungeheuer 麒麟园共 29 公顷、酒庄持有 2.15 公顷，东南坡 120–170m 海拔；红砂岩/玄武岩/贝壳石灰岩"
                     "砾土，坡位中段不受西风影响具相对成熟优势。葡萄冷藏 8 小时后 16–18°C 低温发酵，20% 于小木桶发酵。"),
         "aroma": "精致果酸、优雅甜美果香与热带水果交互。",
         "palate": "细腻果酸；资料方引 19 世纪俾斯麦 anecdote——饮后惊呼「味道非常惊人」；园名可追溯至 1460 年「Ungehuwer」一词。",
         "serving_temp": "8–10°C", "alcohol": "12.0%vol",
         "awards": "Meiningers Best of Riesling 2024 91 分、Vinum Riesling Champion 2024 91 分-金奖（自述）"},
        {"name_zh": "Kirchenstück 教堂园雷司令 GG", "name_en": "Kirchenstück Riesling GG", "appellation": "Forst, Pfalz · Kirchenstück 特级园",
         "type": "德国高级优质葡萄酒 · 特级园（GG）", "grapes": "雷司令",
         "specs": "残糖 5.0 g/L · 总酸 7.8 g/L",
         "winemaking": ("18 世纪福斯特居民在此园山丘建圣玛格丽特教堂；1828 年巴伐利亚王室土地测绘中「教堂后面的地块」"
                     "获最高土壤质量等级 65；只种雷司令；红砂岩/石灰岩/沙壤土与玄武岩。精选 CYRIAKUS，CO₂ 保护下压榨 18 小时，"
                     "20% 于普法尔茨木桶发酵。"),
         "aroma": "完全成熟的桃/苹果伴白色花香，带一丝蜂蜜与矿物感。",
         "palate": "口腔穿透力强，细腻酸度层次分明；资料方称陈年潜力巨大。",
         "serving_temp": "8–10°C", "alcohol": "13.5%vol",
         "awards": "Meiningers Best of Riesling 2024 91 分、Vinum Riesling Champion 2024 91 分-金奖（自述）"},
    ],
    "法尔兹福斯特村三代酒庄（1767 制桶厂起源·1935 建庄，自述）；五大顶级园；21 公顷 + Ungeheuer 2.15 公顷（自述）；7 款酒建档。",
))

# ---------------------------------------------------------------- 4. Baldauf
ENTITIES.append(winery(
    "winery-baldauf", "巴尔道夫酒庄", "Weingut Baldauf Ramsthal", ["Baldauf"],
    "region-franken", "拉姆斯塔尔 Ramsthal（弗兰克萨勒河谷）",
    [g("西万尼", "Silvaner"), g("雷司令", "Riesling")],
    {
        "位置": "弗兰肯法兰克萨勒河谷（Franconian Saale Valley）拉姆斯塔尔；葡萄园靠近巴特基辛格（Bad Kissingen）温泉小镇。",
        "历史": "1966 年 Karl-Heinz 与 Thekla Baldauf 创立；1996 年起由 Gerald 与 Ralf Baldauf 兄弟共同管理——传统与现代的结合。",
        "风格": ("可持续生态葡萄栽培（有机原则）；介壳灰岩（Muschelkalk）土壤——浅海环境海洋沉积形成的石灰岩，"
               "底土多为泥灰岩或石灰岩；土层薄，葡萄根系常穿透岩层获取深层水分与养分，赋予酒款更多矿物特征与鲜明个性。"),
    },
    [
        {"name_zh": "西万尼干型（珍藏）", "name_en": "Silvaner trocken", "appellation": "Franken（介壳灰岩园）",
         "type": "德国优质葡萄酒 · 干型", "grapes": "西万尼",
         "specs": "残糖 3.7 g/L · 总酸 6.3 g/L",
         "aroma": "新鲜黄绿色；杯中成熟绿色水果（青橘、黄瓜）香气，清新怡人。",
         "palate": ("从清新果味到岩石带来的矿物感，收尾甚至有一丝汽油气息；酸度明亮透明，酒体如仲夏山泉般干净，"
                  "浸染山间野果。"),
         "serving_temp": "8–10°C", "alcohol": "12.5%vol",
         "awards": "2020 中国 WINE100 葡萄酒竞赛推荐（自述）"},
        {"name_zh": "雷司令（甜型）", "name_en": "Riesling (sweet)", "appellation": "Franken · 巴特基辛格附近",
         "type": "德国优质葡萄酒 · 甜型", "grapes": "雷司令",
         "specs": "残糖 18 g/L · 总酸 8.3 g/L",
         "winemaking": ("介壳灰岩土壤、有机原则种植并按质量指南严格把控；成熟期采收，冷浸渍后轻压取甜型葡萄；"
                     "冷却发酵后置于更长时间的细酒泥储罐，残糖相对平衡。"),
         "aroma": "桃与杏香气。",
         "palate": "优雅甜度、精致酸度结构、细腻矿物风味，干净纯粹。",
         "serving_temp": "8–10°C", "alcohol": "10.5%vol",
         "pairing": "鱼、海鲜与亚洲菜皆宜。"},
    ],
    "弗兰肯法兰克萨勒河谷酒庄（1966 创立，兄弟经营）；介壳灰岩薄土 + 生态种植；西万尼与雷司令 2 款建档。",
))

# ---------------------------------------------------------------- 5. Fürst Hohenlohe Oehringen
ENTITIES.append(winery(
    "winery-fuerst-hohenlohe", "霍恩王储酒庄", "Weingut Fürst Hohenlohe Oehringen", ["Fürst Hohenlohe"],
    "region-wurttemberg", "厄尔宁根 Öhringen（符腾堡）",
    [g("雷司令", "Riesling"), g("黑皮诺", "Spätburgunder"), g("霞多丽", "Chardonnay"),
     g("林伯格", "Lemberger"), g("品丽珠", "Cabernet Franc"), g("梅洛", "Merlot"),
     g("赤霞珠", "Cabernet Sauvignon"), g("马尔贝克", "Malbec")],
    {
        "位置": ("符腾堡厄尔宁根（Öhringen）；底土为重 Keuper、黏土含量高，山脊有霍恩王储平原独有的浅层壳石灰岩地平线。"
               "vdp 德国葡萄酒联盟协会成员；2008 年起有机葡萄栽培。"),
        "历史（自述）": "资料方自述：酒庄成立于 1256 年，被认为是德国历史最悠久的家族企业。",
        "Verrenberger 维伦伯格园": ("1260 年文献首载，同名村庄以园命名；陡峭朝南坡 260–310m 海拔、坡度达 45%；"
                              "日照充足成熟气候佳；山坡略有凹槽使葡萄园不受风暴影响；坡基部分贝壳石灰沉积。"),
        "H.A.D.E.S.": ("1986 年五位斯瓦比安种植者联合成立「新橡木桶研究小组」（Weinsberg 葡萄栽培学院科学支持），"
                    "后创立 Deutsches Barrique-Forum 德国橡木桶协会；带 H.A.D.E.S. 标识的酒款均列为高品质葡萄酒。"),
    },
    [
        {"name_zh": "雷司令 VDP.Gutswein（区域级）", "name_en": "Riesling VDP.Gutswein", "appellation": "Württemberg",
         "type": "VDP.Gutswein 区域级 · 干型", "grapes": "雷司令",
         "specs": "残糖 5.3 g/L · 总酸 8.3 g/L",
         "aroma": "浅禾杆黄；柑橘/苹果与淡淡菠萝香气。",
         "palate": "酸度爽利、果味美妙，亦可清饮。",
         "serving_temp": "6–8°C", "alcohol": "12%vol",
         "pairing": "意面、蘑菇馅饺子、烤猪里脊、香肠（猪肉或野味）、培根、煎/烤三文鱼、烟熏三文鱼烤土豆。"},
        {"name_zh": "雷司令 VDP.Gutswein（甜型）", "name_en": "Riesling VDP.Gutswein (sweet)", "appellation": "Württemberg",
         "type": "VDP.Gutswein 区域级 · 甜型", "grapes": "雷司令",
         "specs": "残糖 38.9 g/L · 总酸 7.2 g/L",
         "aroma": "成熟雷司令浆果/桃/甜瓜风味。",
         "palate": ("酒体饱满，桃/橘子/蜂蜜/姜果味；酸与残糖比约 1:5，甜而不过分，果味优雅。"),
         "serving_temp": "6–8°C", "alcohol": "10.5%vol",
         "pairing": "亚洲酸辣甜苦菜、寿司、烤猪/鸡、烧烤排骨、火焰蛋糕、蜂蜜芥末三文鱼、培根山羊奶酪、蓝莓烤布里、苹果派。"},
        {"name_zh": "雷司令 VDP.Ortswein（村级）", "name_en": "Riesling VDP.Ortswein", "appellation": "Württemberg",
         "type": "VDP.Ortswein 村级 · 半甜", "grapes": "雷司令",
         "specs": "残糖 16.7 g/L · 总酸 7.9 g/L",
         "aroma": "浅禾杆黄；荔枝、芒果与成熟桃的异域风味完美组合。",
         "palate": "中等酒体；口中甜瓜、熟菠萝与柑橘；酸度与果糖融合完美，是餐搭多面手。",
         "alcohol": "12%vol",
         "pairing": "各类亚洲菜、寿司、烟熏三文鱼、蛋糕、意面（配山羊奶酪/鱼/甲壳类）、奶酪面、香肠、派、野猪炖肉。"},
        {"name_zh": "Verrenberger 雷司令 VDP.Grosses Gewächs", "name_en": "Verrenberger Riesling VDP.Grosses Gewächs", "appellation": "Öhringen · Verrenberger 园",
         "type": "VDP.Grosses Gewächs 特级园 · 半甜", "grapes": "雷司令",
         "specs": "残糖 47.9 g/L · 总酸 6.7 g/L",
         "aroma": "浓郁果味/苹果/猕猴桃/红色浆果。",
         "palate": "酸度中等，口中多汁带咸感，甜度相对适中，新鲜优雅、口感圆润，矿物收尾中长。",
         "serving_temp": "6–8°C", "alcohol": "10.0%vol"},
        {"name_zh": "Verrenberger 雷司令 GG（干型）", "name_en": "Verrenberger Riesling GG trocken", "appellation": "Öhringen · Verrenberger 园",
         "type": "VDP.GG 特级园 · 干型", "grapes": "雷司令",
         "specs": "残糖 0.3 g/L · 总酸 6.6 g/L",
         "winemaking": "100% 大橡木桶陈酿，且全部为旧桶。",
         "aroma": "非常浓缩的雷司令，成熟芒果/木瓜/杏果味。",
         "palate": "酒体饱满、酸度成熟，收尾风味高度融合；富含矿物，陈年潜力很长。",
         "serving_temp": "6–8°C", "alcohol": "12.5%vol",
         "awards": "Falstaff 葡萄酒指南 2022 92 分（自述）"},
        {"name_zh": "Verrenberger 黑皮诺 GG", "name_en": "Verrenberger Spätburgunder GG", "appellation": "Öhringen · Verrenberger 园",
         "type": "VDP.GG 特级园 · 干型", "grapes": "黑皮诺",
         "specs": "残糖 0.3 g/L · 总酸 6.2 g/L",
         "winemaking": "100% 橡木桶陈酿，其中 2/3 为新桶。",
         "aroma": "浓郁细腻的黑皮诺，成熟树莓/黑莓果味融合。",
         "palate": ("酒体密度很高、陈年潜力巨大；独特而细腻的单宁结构由酸度支撑；建议提前 2 小时开瓶。"),
         "alcohol": "12%vol",
         "awards": "Eichelmann 2018 91 分、Falstaff 葡萄酒指南 2024 93 分（自述）"},
        {"name_zh": "H.A.D.E.S.「Ex flammis orior」红葡萄酒", "name_en": "H.A.D.E.S. Ex flammis orior", "appellation": "Württemberg · H.A.D.E.S.",
         "type": "混酿红葡萄酒（Lemberger 70% / 品丽珠 20% / 梅洛 10%）· 干型",
         "grapes": "林伯格、品丽珠、梅洛",
         "specs": "残糖 1.1 g/L · 总酸 5.5 g/L",
         "winemaking": "100% 橡木桶陈酿（2/3 新桶）；资料方称需 5 年才达最佳成熟度。",
         "aroma": "宝石红色体；浓郁细腻香料气息、成熟黑莓、烟熏、黑胡椒与肉桂。",
         "palate": ("口中平衡迷人，细腻酸度注入丰富结构，成熟支撑单宁与果味（黑莓/黑樱桃/接骨木）延伸出长收尾；"
                  "建议提前 2–3 小时开瓶。"),
         "alcohol": "14%vol",
         "awards": "Meininger's 红酒竞赛 2021 第一名（自述）"},
        {"name_zh": "H.A.D.E.S.「In Senio」红葡萄酒", "name_en": "H.A.D.E.S. In Senio", "appellation": "Württemberg · H.A.D.E.S.",
         "type": "混酿红葡萄酒（梅洛 55% / 品丽珠 35% / 赤霞珠 5% / 马尔贝克 5%）· 干型",
         "grapes": "梅洛、品丽珠、赤霞珠、马尔贝克",
         "specs": "残糖 1.7 g/L · 总酸 5.2 g/L",
         "winemaking": "100% 橡木桶陈酿（2/3 新桶）；资料方称其为面向未来的酒款，「老年」方显完美。",
         "aroma": "深樱桃红色体；桑葚/肉豆蔻/阿拉比卡咖啡香气。",
         "palate": ("丰富酸度与成熟单宁支撑结构；黑醋栗/丁香/黑巧克力伴明显桶香；口中浓厚，前段厚重、中段壮丽、"
                  "后段绵长——资料方称其为德国新一代红酒的领导者之一。"),
         "alcohol": "14%vol",
         "awards": "Vinum 葡萄酒指南 17/20（约 91–92 分）、Falstaff 葡萄酒指南 2018 91 分（自述）"},
        {"name_zh": "H.A.D.E.S. 霞多丽", "name_en": "H.A.D.E.S. Chardonnay", "appellation": "Württemberg · H.A.D.E.S.",
         "type": "单一品种白葡萄酒 · 干型", "grapes": "霞多丽",
         "specs": "残糖 0.1 g/L · 总酸 5.1 g/L",
         "winemaking": "100% 橡木桶陈酿（2/3 新桶）。",
         "aroma": "香气浓郁，柑橘风味与橙皮。",
         "palate": "平衡清新，看似柔和却有结构，多汁而有力，木桶融合良好；甜果与活泼酸度形成鲜明对比，密度与集中度印象深刻。",
         "alcohol": "13.5%vol"},
        {"name_zh": "Verrenberger 雷司令冰酒", "name_en": "Verrenberger Riesling Eiswein", "appellation": "Öhringen · Verrenberger 园 · 0.375L",
         "type": "VDP.GG 特级园 · 冰酒（甜型）", "grapes": "雷司令",
         "specs": "残糖 188 g/L · 总酸 6.8 g/L",
         "aroma": "非常浓缩的冰酒，成熟芒果/杏果香。",
         "palate": "惊艳的甜度由成熟酸度支撑、收尾持久；高糖高酸具数十年陈年潜力。",
         "serving_temp": "6–8°C", "alcohol": "6.5%vol"},
    ],
    "符腾堡厄尔宁根酒庄（自述 1256 年创立、德国最老家族企业）；vdp 成员、2008 起有机（自述）；Verrenberger 陡坡特级园 + H.A.D.E.S. 橡木桶系列；10 款酒建档。",
))

# ---------------------------------------------------------------- 6. Karl-Haidle
ENTITIES.append(winery(
    "winery-karl-haidle", "卡尔海德酒庄", "Weingut Karl-Haidle", ["Karl-Haidle"],
    "region-wurttemberg", "施泰滕 Stetten（斯图加特附近·雷姆斯河谷侧谷）",
    [g("雷司令", "Riesling")],
    {
        "位置": ("符腾堡斯图加特附近的施泰滕（Stetten）村，雷姆斯山谷侧谷；施泰滕酒村一直以雷司令闻名，"
               "是符腾堡产区的典型代表。"),
        "历史": ("山谷最古老的酒庄之一；Stettener Pulvermächer 被视为雷司令首选地点，让酒庄早期成名；"
               "酒庄正上方是 Stettener Y-Burg（巨大砖石结构环绕的阶梯式陡坡）；村另一侧为 Stettener Mönchberg。"),
        "理念": ("「好葡萄酒是在葡萄园里酿造的，而不是在酒窖里酿造的」；与自然和谐相处是头等大事；"
               "精心、有机、质量导向的种植 + 复杂手工劳作与产量调节；今日约 23 公顷生物动力种植面积（自述）。"),
    },
    [
        {"name_zh": "Stettener 雷司令 VDP.Ortswein（生物动力）", "name_en": "Stettener Riesling VDP.Ortswein (biodynamic)", "appellation": "Stetten, Württemberg",
         "type": "VDP.Ortswein 村级 · 干型（生物动力）", "grapes": "雷司令",
         "specs": "残糖 4.1 g/L · 总酸 7.6 g/L",
         "winemaking": ("手工采收、轻压、自然发酵；于大木桶中成熟至装瓶，更显优雅精致；贫瘠砂岩与泥灰质石灰岩土壤；"
                     "老藤小浆果增强个性。"),
         "aroma": "一缕花香与矿物感——Stetten 位于雷姆斯河谷侧谷、气候凉爽，所产雷司令以此著称。",
         "palate": ("矿物与活泼酸度是 Stetten 雷司令的典型特征，长收尾展现无可比拟的鲜味（savory）；"
                  "资料方称老藤小浆果增强其特征。"),
         "alcohol": "12.5%vol",
         "awards": "Meiningers Best of Riesling 2023 89 分（自述）"},
    ],
    "符腾堡施泰滕村老牌酒庄（生物动力约 23 公顷·自述）；Pulvermächer/Y-Burg/Mönchberg 园；「葡萄园中酿造」理念；1 款村级雷司令建档。",
))

# ---------------------------------------------------------------- 7. Jakob Jung
ENTITIES.append(winery(
    "winery-jakob-jung", "荣格酒庄", "Weingut JAKOB JUNG", ["Jakob Jung"],
    "region-rheingau", "埃尔巴赫 Erbach（莱茵高）",
    [g("雷司令", "Riesling")],
    {
        "位置": "莱茵高埃尔巴赫（Erbach）市中心。",
        "历史": ("自 1799 年家族经营；原为传统农业综合企业（祖先也种植其他粮食作物）；1969 年 Ludwig Jung 在父亲早逝后"
               "（时年 18 岁）接管，将混合型企业转变为纯粹酒庄；2008 年现任庄主 Alex 接管并持续购入更多葡萄园——"
               "葡萄园面积扩大五倍，购入主楼对面 250 年历史的岩石酒窖（地下八米），瓶装酒至今 11°C 恒温储存（自述）。"),
        "葡萄园": ("Steinmorgen 施泰因莫根：1211 年文献首载，「一个早晨」工作量之地，黄壤土布满鹅卵石；"
                "Michelmark 米歇尔马克：源自古高地德语 michil/中古高地德语 michel「大财产」，西南缓坡穹顶，"
                "深层砾质黄土 + 第三纪泥灰岩 + 石灰岩；Hohenrain 高霖园：1519 年以「Wingart des Reyngen」首载，"
                "朝南坡日照至傍晚 + 西侧 3 米高墙挡风保温，深层黄土与第三纪泥质土供水理想；"
                "Siegelsberg 锁山园：页岩土壤，朝南 15% 坡度海拔 100m，可眺望莱茵河（源文档另提及一处城堡名，口径待核）。"),
    },
    [
        {"name_zh": "埃尔巴赫雷司令干型 VDP.Ortswein（2023）", "name_en": "Erbacher Riesling trocken VDP.Ortswein", "appellation": "Erbach, Rheingau",
         "type": "VDP.Ortswein 村级 · 干型", "grapes": "雷司令",
         "specs": "残糖 7.7 g/L · 总酸 7.3 g/L",
         "winemaking": "全部葡萄产自家乡埃尔巴赫；严格精选手工采收、轻压后不锈钢罐冷却慢发酵，酒泥储存至 5 月，初夏装瓶。",
         "aroma": "浓郁雷司令果味伴强矿物感；桃与百香果风味明显。",
         "palate": "细腻酸度适中，活泼而复杂。",
         "serving_temp": "8–10°C", "alcohol": "12.0%vol"},
        {"name_zh": "Steinmorgen 雷司令 VDP.Erste Lage", "name_en": "Steinmorgen Riesling VDP.Erste Lage", "appellation": "Erbach, Rheingau · Steinmorgen 园",
         "type": "VDP.Erste Lage 一级园 · 干型", "grapes": "雷司令",
         "specs": "残糖 6.6 g/L · 总酸 7.3 g/L",
         "winemaking": ("东南至朝南坡 90–120m 海拔、坡度 10–20%、覆盖 18 公顷；1211 年文献首载，视为布满石头之地，"
                     "面积相当于「一个早晨」的工作量；黄壤土满布鹅卵石。手工去梗破皮、数小时浸渍后轻压，"
                     "1/3 于传统橡木桶发酵，酒窖长时间细腻陈酿，初夏装瓶。"),
         "aroma": "清晰酸度结构、活力与矿物感。",
         "palate": ("口中几乎带电的张力——资料方形容为「一块带电的石头」；部分木桶陈酿赋予细腻口感与长收尾。"),
         "serving_temp": "10–12°C", "alcohol": "12.5%vol",
         "awards": "LagenCup aus Berlin 94 分（自述）"},
        {"name_zh": "Michelmark 雷司令 Kabinett VDP.Erste Lage", "name_en": "Michelmark Riesling Kabinett VDP.Erste Lage", "appellation": "Erbach, Rheingau · Michelmark 园",
         "type": "VDP.Erste Lage 一级园 · Kabinett", "grapes": "雷司令",
         "specs": "残糖 39.4 g/L · 总酸 7.6 g/L",
         "winemaking": ("埃尔巴赫北出口往 Kiedrich 方向；葡萄藤在穹顶缓坡朝西南；表层很深的部分砾质黄土，部分区域以第三纪"
                     "泥灰岩为主，两地之间石灰岩带来中高矿物感。严格精选手工采收破皮，不锈钢罐发酵陈化，收获后春天装瓶。"),
         "aroma": "菠萝、芒果等细腻异域水果风味。",
         "palate": ("经典 Kabinett——极强酸度相衬的果甜，资料方称酒精度很高亦甚美味；酒庄格言「Ergo Bibamus：畅饮吧！」。"),
         "serving_temp": "10–12°C", "alcohol": "10.0%vol"},
        {"name_zh": "Hohenrain 高霖园雷司令 VDP.GG", "name_en": "Hohenrain Riesling VDP.GG", "appellation": "Erbach, Rheingau · Hohenrain 园",
         "type": "VDP.GG 特级园 · 干型", "grapes": "雷司令",
         "specs": "残糖 5.1 g/L · 总酸 8.0 g/L",
         "winemaking": ("1519 年以「Wingart des Reyngen」首载，位于埃尔巴赫老城中心以南；朝南坡日照至傍晚，西侧 3 米高墙"
                     "挡冷风和保温；深层黄土与第三纪泥质土供水理想。手工去梗破皮、数小时浸渍后轻压，1/3 传统橡木桶发酵，"
                     "酒泥长储至 7 月，夏末装瓶。"),
         "aroma": "深邃感、浓郁果味；部分橡木桶陈酿香气。",
         "palate": "饱满而不失优雅。",
         "serving_temp": "10–12°C", "alcohol": "12.5%vol",
         "awards": "LagenCup aus Berlin 94 分（自述）"},
        {"name_zh": "Siegelsberg 锁山园雷司令 VDP.GG", "name_en": "Siegelsberg Riesling VDP.GG", "appellation": "Erbach, Rheingau · Siegelsberg 园",
         "type": "VDP.GG 特级园 · 干型", "grapes": "雷司令",
         "specs": "残糖 5.6 g/L · 总酸 8.6 g/L",
         "winemaking": ("页岩土壤，朝南山丘 15% 坡度、海拔 100m，可眺望莱茵河（源文档另提及一处城堡名，口径待核）；"
                     "日照充足使葡萄早花、完全成熟。手工去梗破皮、数小时浸渍后轻压，100% 不锈钢罐发酵，酒泥长储至 7 月，"
                     "夏末装瓶。"),
         "aroma": "清澈咸鲜、强矿物感。",
         "palate": "独特酒体与成熟酸度；资料方称可酿出强矿物、成熟酸度的耐存酒款。",
         "serving_temp": "10–12°C", "alcohol": "12.5%vol",
         "awards": "LagenCup aus Berlin 94 分（自述）"},
    ],
    "莱茵高埃尔巴赫家族酒庄（1799 年起·自述）；2008 年 Alex 接管、五倍扩园 + 250 年岩石酒窖（自述）；四个一级/特级园雷司令 + 村级，5 款建档。",
))

# ---------------------------------------------------------------- fix typo guard + write
def main():
    # sanity: the Weißburgunder palate string above contains a stray latin fragment; normalize.
    for e in ENTITIES:
        for w in e["attributes"]["wines"]:
            if "muskmelon" in w.get("palate", ""):
                w["palate"] = w["palate"].replace(" muskmelon ", " 甜瓜 ")
    OUT.write_text(json.dumps({"description": "German wineries decomposed from Zhengzhou Teng'an product introduction (2025-03). Self-reported figures pending.", "entities": ENTITIES}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    n_wines = sum(len(e["attributes"]["wines"]) for e in ENTITIES)
    print(f"wrote {OUT.relative_to(ROOT)}: {len(ENTITIES)} wineries, {n_wines} wines")


if __name__ == "__main__":
    main()
