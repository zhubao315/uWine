"""AI Sommelier advisory layer — serving, pairing, tasting, poetry.

This module is the single source of truth for the *advisory* rules that sit
on top of the recommendation engine. It is deliberately deterministic and
style-level:

- No per-bottle claims. Candidates are grape varieties and appellations, so
  every temperature / glass / decanting statement is phrased as "this style
  usually ...", never as a judgement about a specific bottle in front of the
  user.
- No invented prices, scores, winery histories or tasting conclusions.
- Decanting is never derived mechanically from vintage. Age is not in the
  candidate data, so the advice always defers to the actual bottle condition.

The rules follow the professional frameworks described in the AI Sommelier
Skill (`skills/ai-sommelier/references/`): WSET systematic tasting structure,
ASI food-and-wine pairing logic (acid/fat, tannin/protein, sweetness/heat),
and uWine's own knowledge corpus (VT-001..012, WM-001..012).

Run `python3 -m pipelines.sommelier.export` to publish the derived payload to
`data/seed/sommelier-advice.json`.
"""
from __future__ import annotations

from typing import Any, Callable

from pipelines.sommelier.recommendation import EXPLANATION_META

# ---------------------------------------------------------------------------
# Small helpers
# ---------------------------------------------------------------------------

BODY_ZH = {"light": "轻盈", "medium": "中等", "full": "饱满"}
LEVEL_ZH = {"low": "低", "medium": "中", "high": "高"}
COLOR_ZH = {"red": "红葡萄酒", "white": "白葡萄酒"}


def _text(candidate: dict[str, Any]) -> str:
    return " ".join(
        str(candidate.get(k) or "")
        for k in ("name_zh", "name_en")
    ) + " " + " ".join(candidate.get("styles") or [])


def _is_sparkling(c: dict[str, Any]) -> bool:
    t = _text(c).lower()
    return any(k in t for k in ("起泡", "气泡", "sparkling", "mousseux", "champagne", "香槟"))


def _is_fortified(c: dict[str, Any]) -> bool:
    t = _text(c).lower()
    return any(k in t for k in ("加强", "fortified", "波特", "porto", "雪莉", "sherry", "马德拉", "madeira"))


def _is_sweet_style(c: dict[str, Any]) -> bool:
    if c.get("sweetness") in ("off-dry", "sweet", "luscious"):
        return True
    t = _text(c)
    return any(k in t for k in ("甜", "贵腐", "冰酒", "晚收", "风干"))


def _sherry_style(c: dict[str, Any]) -> str | None:
    t = _text(c).lower()
    if "fino" in t or "manzanilla" in t:
        return "fino"
    if "oloroso" in t or "amontillado" in t or "palo cortado" in t:
        return "oloroso"
    return None


# ---------------------------------------------------------------------------
# Serving rules
#
# The payload is exported in compact form (temperature range + short codes for
# glass / decanting / storage), and the human-readable text lives once in
# SERVING_TEXT. This keeps the embedded page payload small while keeping one
# source of truth for every string.
# ---------------------------------------------------------------------------

SERVING_TEXT: dict[str, dict[str, str]] = {
    "glass": {
        "sparkling": "郁金香形起泡酒杯|收口保留气泡，杯肚留出香气空间。",
        "fortified": "小号郁金香杯 / 雪莉杯|小杯量便于控制温度与饮用量。",
        "sweet": "小号甜酒杯|小杯型聚拢甜酒香气，避免一次倒太多。",
        "white_full": "大肚白葡萄酒杯（勃艮第杯型）|较大杯肚给饱满白葡萄酒留出香气与回旋空间。",
        "white_light": "白葡萄酒杯（较小 U 形杯）|较小杯型有助于保持低温与清新香气。",
        "red_light": "勃艮第杯 / 通用品酒杯|大杯肚柔化香气，适合轻盈红葡萄酒。",
        "red_full": "波尔多杯|较高的杯身引导香气，适配中等至饱满红葡萄酒。",
        "generic": "通用品酒杯|结构数据不足，通用杯型是最稳妥的选择。",
    },
    "decant": {
        "red_high": "建议醒酒 45–90 分钟|单宁充沛的年轻红酒通过醒酒增加氧气接触，柔化口感；但具体时间必须按瓶中状态调整，不能只按年份推算。",
        "red_medium": "可视状态醒酒 20–40 分钟|中等单宁并非必须醒酒；若开瓶后香气封闭，可短时间换瓶。",
        "red_light": "通常无需醒酒|轻单宁红酒过度醒酒会损失果香；开瓶后直接饮用即可。",
        "white": "通常无需醒酒|白葡萄酒以低温与新鲜香气为先；仅在出现还原味时短暂换瓶。",
        "unknown": "视瓶中状态判断|缺少足够结构数据；开瓶后先闻香再决定是否换瓶。",
    },
    "after": {
        "sparkling": "塞紧酒塞并冷藏，尽量在 1–2 天内喝完；气泡会随时间减弱。",
        "fortified": "塞紧后阴凉或冷藏保存，可维持数周；风味会随氧化缓慢变化。",
        "sweet": "塞紧冷藏，通常可保存 3–5 天；高糖与高酸有助于延缓氧化。",
        "white": "塞紧冷藏，通常 2–3 天内喝完。",
        "red": "塞紧置于阴凉处，通常 2–3 天内喝完。",
        "generic": "塞紧冷藏，尽快饮用。",
    },
    "temp_note": {
        "sparkling": "起泡酒低温侍酒以保留气泡与酸度；倒入杯中会自然回温。",
        "fortified_fino": "Fino / Manzanilla 类雪莉宜冷饮，开瓶后尽快饮用。",
        "fortified": "加强酒通常略低于室温饮用；甜型加强酒可再低 1–2°C。",
        "sweet": "甜酒低温侍酒以平衡甜度、保持酸度骨架。",
        "white_full": "饱满型白葡萄酒略高于轻白，利于释放香气与质地。",
        "white_light": "轻至中等酒体白葡萄酒低温侍酒，保持清爽感。",
        "red_full": "饱满、单宁充沛的红酒不宜过热；超过 20°C 酒精感会压住果香。",
        "red_light": "轻酒体红酒可轻微冰镇，突出果香、降低酒精刺激。",
        "red_medium": "中等酒体红酒在 15–17°C 通常最平衡。",
        "generic": "结构数据不足，给出通用区间；以实际风格调整。",
    },
}


def compact_serving(candidate: dict[str, Any]) -> dict[str, Any]:
    """Return the compact serving code used in the exported payload."""
    color = candidate.get("color") or ""
    body = candidate.get("body") or ""
    tannin = candidate.get("tannin") or ""

    if _is_sparkling(candidate):
        return {"t": [6, 10], "tc": "sparkling", "g": "sparkling", "d": "unknown", "s": "sparkling"}
    if _is_fortified(candidate):
        if _sherry_style(candidate) == "fino":
            return {"t": [7, 10], "tc": "fortified_fino", "g": "fortified", "d": "unknown", "s": "fortified"}
        return {"t": [13, 16], "tc": "fortified", "g": "fortified", "d": "unknown", "s": "fortified"}
    if _is_sweet_style(candidate):
        return {"t": [6, 8], "tc": "sweet", "g": "sweet", "d": "unknown", "s": "sweet"}

    if color == "white":
        if body == "full":
            return {"t": [10, 13], "tc": "white_full", "g": "white_full", "d": "white", "s": "white"}
        return {"t": [8, 10], "tc": "white_light", "g": "white_light", "d": "white", "s": "white"}

    if color == "red":
        if body == "full" or tannin == "high":
            return {"t": [16, 18], "tc": "red_full", "g": "red_full", "d": "red_high", "s": "red"}
        if body == "light":
            return {"t": [13, 15], "tc": "red_light", "g": "red_light", "d": "red_light", "s": "red"}
        decant = "red_medium" if tannin == "medium" else "red_light"
        return {"t": [15, 17], "tc": "red_medium", "g": "red_full", "d": decant, "s": "red"}

    return {"t": [12, 16], "tc": "generic", "g": "generic", "d": "unknown", "s": "generic"}


def serving_advice(candidate: dict[str, Any]) -> dict[str, Any]:
    """Return full style-level serving guidance for one candidate."""
    code = compact_serving(candidate)
    lo, hi = code["t"]
    glass_name, glass_why = SERVING_TEXT["glass"][code["g"]].split("|", 1)
    decant_label, decant_reason = SERVING_TEXT["decant"][code["d"]].split("|", 1)
    decant_needed: bool | None
    decant_minutes: list[int] | None
    if code["d"] == "red_high":
        decant_needed, decant_minutes = True, [45, 90]
    elif code["d"] == "red_medium":
        decant_needed, decant_minutes = None, [20, 40]
    elif code["d"] in ("red_light", "white"):
        decant_needed, decant_minutes = False, None
    else:
        decant_needed, decant_minutes = None, None

    basis: list[str] = []
    color = candidate.get("color") or ""
    if color:
        basis.append(f"颜色：{COLOR_ZH.get(color, color)}")
    if candidate.get("body"):
        basis.append(f"酒体：{BODY_ZH.get(candidate['body'], candidate['body'])}")
    if candidate.get("tannin"):
        basis.append(f"单宁：{LEVEL_ZH.get(candidate['tannin'], candidate['tannin'])}")
    if candidate.get("acidity"):
        basis.append(f"酸度：{LEVEL_ZH.get(candidate['acidity'], candidate['acidity'])}")
    if _is_sparkling(candidate):
        basis.append("识别为起泡酒风格")
    elif _is_fortified(candidate):
        basis.append("识别为加强酒风格")
    elif _is_sweet_style(candidate):
        basis.append("识别为甜型风格")

    return {
        "temperature": {
            "min_c": lo,
            "max_c": hi,
            "label": f"{lo}–{hi}°C",
            "note": SERVING_TEXT["temp_note"][code["tc"]],
        },
        "glass": {"name": glass_name, "why": glass_why},
        "decant": {
            "needed": decant_needed,
            "minutes": decant_minutes,
            "label": decant_label,
            "reason": decant_reason,
        },
        "after_opening": SERVING_TEXT["after"][code["s"]],
        "basis": basis,
        "scope": "style",
        "scope_note": "以上为风格级建议，不是对某一瓶酒的适饮判断；实际状态需开瓶后确认。",
    }


# ---------------------------------------------------------------------------
# Food pairing principles
# ---------------------------------------------------------------------------

PAIRING_PRINCIPLES: dict[str, dict[str, Any]] = {
    "red_meat": {
        "label": "红肉（牛排、羊肉、野味）",
        "wants": {"body": "full", "tannin": "high", "acidity": "medium"},
        "why": [
            "蛋白质与脂肪会削弱单宁的涩感，高单宁红酒因此变得柔顺。",
            "酸度能切开油脂，避免口感被脂肪糊住。",
            "酒体需要与菜肴重量匹配；轻酒体配厚切牛排会被完全压住。",
        ],
        "avoid": "单宁过低、酒体过轻的酒款；以及酒精过高、缺少酸度支撑的酒款。",
        "examples": ["赤霞珠", "西拉", "内比奥罗", "丹魄"],
    },
    "game": {
        "label": "野味（鹿肉、野禽）",
        "wants": {"body": "full", "tannin": "medium", "acidity": "high"},
        "why": [
            "野味风味浓度高，需要结构相当、带香料感的酒款。",
            "较高酸度能平衡野味的铁质与土腥感。",
            "中等单宁比高单宁更不容易放大干涩感。",
        ],
        "avoid": "过于轻盈、果味主导而缺少结构的酒款。",
        "examples": ["黑皮诺", "西拉", "内比奥罗"],
    },
    "poultry": {
        "label": "禽类（鸡肉、鸭肉）",
        "wants": {"body": "medium", "tannin": "medium", "acidity": "medium"},
        "why": [
            "禽类蛋白质结构较红肉细腻，中等酒体通常更匹配。",
            "酱汁与烹饪方式往往比肉类本身更决定搭配：奶油酱偏向高酸，烤制偏向中等单宁。",
        ],
        "avoid": "单宁过重、酒体过厚的酒款会压过白肉与鸭胸的细腻感。",
        "examples": ["黑皮诺", "桑娇维塞", "霞多丽（经橡木）"],
    },
    "white_fish": {
        "label": "白肉鱼（鲈鱼、鳕鱼、三文鱼）",
        "wants": {"body": "light", "tannin": "low", "acidity": "high"},
        "why": [
            "鱼肉细腻，高酸度能提鲜并平衡油脂。",
            "单宁会与鱼油产生金属感，通常应避免。",
            "清蒸、煎烤与奶油酱需要不同的酒体与酸度，酱汁优先于食材分类。",
        ],
        "avoid": "高单宁红葡萄酒；重橡木、低酸的白葡萄酒容易显得笨重。",
        "examples": ["长相思", "阿尔巴利诺", "霞多丽（清爽风格）", "雷司令（干型）"],
    },
    "shellfish": {
        "label": "贝类（生蚝、扇贝、青口）",
        "wants": {"body": "light", "tannin": "low", "acidity": "high"},
        "why": [
            "贝类的咸鲜与矿物感需要高酸度支撑。",
            "单宁会放大腥味与金属感，应避免。",
            "气泡与高酸能清洁口腔，是生蚝的经典搭配方向。",
        ],
        "avoid": "高单宁红酒、重橡木白葡萄酒、低酸且高酒精的酒款。",
        "examples": ["夏布利", "长相思", "阿尔巴利诺", "干型起泡酒"],
    },
    "vegetarian": {
        "label": "素食（蔬菜、菌菇、豆类）",
        "wants": {"body": "medium", "tannin": "low", "acidity": "high"},
        "why": [
            "蔬菜的苦味与土质风味容易被高单宁放大。",
            "菌菇的鲜味（umami）与中等酒体、带泥土感的红酒更协调。",
            "高酸度能提亮蔬菜的甜味。",
        ],
        "avoid": "单宁强劲、橡木重的酒款；芦笋、朝鲜蓟等蔬菜本身会放大苦涩感。",
        "examples": ["黑皮诺", "佳美", "长相思", "干型雷司令"],
    },
    "mushroom": {
        "label": "菌菇（香菇、牛肝菌、松露）",
        "wants": {"body": "medium", "tannin": "medium", "acidity": "medium"},
        "why": [
            "菌菇的鲜味与泥土气息和带陈年感的红酒有共通风味。",
            "中等单宁与酒体不会压过菌菇的细腻香气。",
        ],
        "avoid": "过于果味奔放、单宁粗糙的年轻红酒。",
        "examples": ["黑皮诺", "内比奥罗", "桑娇维塞"],
    },
    "aged_cheese": {
        "label": "硬质熟成奶酪（帕玛森、切达）",
        "wants": {"body": "full", "tannin": "medium", "acidity": "high"},
        "why": [
            "奶酪的脂肪与咸鲜需要酸度与单宁共同平衡。",
            "熟成奶酪的鲜味会放大单宁的苦涩，因此单宁不宜过高。",
        ],
        "avoid": "单宁过高的年轻红酒；以及搭配蓝纹奶酪时的干型高单宁红酒。",
        "examples": ["桑娇维塞", "丹魄", "干型起泡酒", "雪莉（fino）"],
    },
    "creamy_sauce": {
        "label": "奶油 / 浓酱汁",
        "wants": {"body": "medium", "tannin": "low", "acidity": "high"},
        "why": [
            "酸度是切开奶油与油脂的关键。",
            "高单宁遇到奶油会显得干涩，通常应避免。",
        ],
        "avoid": "低酸、高单宁、重橡木的酒款。",
        "examples": ["霞多丽（经橡木但保持酸度）", "白诗南", "干型雷司令"],
    },
    "fried_food": {
        "label": "油炸 / 酥脆食物",
        "wants": {"body": "light", "tannin": "low", "acidity": "high"},
        "why": [
            "高酸度与气泡能清洁口腔中的油脂。",
            "轻酒体不会让油炸食物显得更厚重。",
        ],
        "avoid": "高单宁、高酒精、重橡木的酒款。",
        "examples": ["干型起泡酒", "长相思", "阿尔巴利诺", "夏布利"],
    },
    "spicy": {
        "label": "辛辣（川菜、湘菜、咖喱）",
        "wants": {"body": "light", "tannin": "low", "acidity": "high"},
        "why": [
            "辣椒素会放大酒精的灼热感与单宁的苦涩感，因此低酒精、低单宁更安全。",
            "微甜或果味充沛的酒款能缓冲辣度；当前候选库均为干型，优先选择高酸、轻酒体。",
            "冰镇能短暂降低辣感，但不要低到掩盖香气。",
        ],
        "avoid": "高酒精、高单宁、重橡木的红葡萄酒。",
        "examples": ["雷司令（干型或微甜）", "长相思", "佳美", "干型起泡酒"],
    },
    "dessert": {
        "label": "甜点（蛋糕、水果挞、巧克力）",
        "wants": {"body": "medium", "tannin": "low", "acidity": "high"},
        "why": [
            "酒的甜度必须不低于甜点，否则会显得酸薄。",
            "高酸度能平衡甜腻感。",
            "当前候选库以干型餐酒为主，缺少甜酒数据；用干型酒配甜点通常不理想。",
        ],
        "avoid": "干型高单宁红酒；以及甜度低于甜点的酒款。",
        "examples": ["贵腐甜酒", "冰酒", "甜型加强酒（需另建数据）"],
    },
}


def pairing_advice(food_key: str, candidate: dict[str, Any]) -> dict[str, Any]:
    """Explain how a candidate fits a food category, structurally.

    Returns fit ('best' | 'good' | 'avoid' | 'unknown'), reasons grounded in
    the candidate's actual attributes, and conflicts to disclose.
    """
    principle = PAIRING_PRINCIPLES.get(food_key)
    if not principle:
        return {"fit": "unknown", "reasons": [], "conflicts": ["未知的食物类别。"]}

    wants = principle["wants"]
    reasons: list[str] = []
    conflicts: list[str] = []

    def level_gap(actual: str | None, want: str) -> int:
        order = {"low": 0, "light": 0, "medium": 1, "high": 2, "full": 2}
        if not actual:
            return 9
        return abs(order.get(actual, 1) - order.get(want, 1))

    checks = [
        ("body", "酒体", {"light": "轻盈", "medium": "中等", "full": "饱满"}),
        ("tannin", "单宁", {"low": "柔和", "medium": "适中", "high": "充沛"}),
        ("acidity", "酸度", {"low": "圆润", "medium": "适中", "high": "清爽"}),
    ]

    matched = 0
    known = 0
    for key, label, zh in checks:
        actual = candidate.get(key)
        if not actual:
            continue
        known += 1
        gap = level_gap(actual, wants[key])
        if gap == 0:
            matched += 1
            reasons.append(f"{label}{zh[actual]}，与这类菜的理想结构一致。")
        elif gap == 1:
            reasons.append(f"{label}{zh[actual]}，略偏离理想值但通常可以接受。")
        else:
            conflicts.append(f"{label}{zh[actual]}与这类菜的结构需求差距较大。")

    if food_key == "spicy" and candidate.get("tannin") == "high":
        conflicts.append("高单宁遇到辣味容易放大苦涩与灼热感。")
    if food_key in ("white_fish", "shellfish") and candidate.get("tannin") == "high":
        conflicts.append("高单宁与鱼贝类油脂可能产生金属感。")
    if food_key == "dessert" and candidate.get("sweetness") == "dry":
        conflicts.append("候选为干型，甜度低于甜点，搭配时容易显得酸薄。")

    if known == 0:
        fit = "unknown"
        reasons.append("该候选缺少结构数据，无法做出有依据的搭配判断。")
    elif conflicts and matched == 0:
        fit = "avoid"
    elif matched >= max(2, known - 1):
        fit = "best"
    elif matched >= 1:
        fit = "good"
    else:
        fit = "avoid"

    return {
        "fit": fit,
        "reasons": reasons[:4],
        "conflicts": conflicts[:3],
        "principle": principle,
    }


# ---------------------------------------------------------------------------
# Tasting framework (WSET-style systematic approach, uWine wording)
# ---------------------------------------------------------------------------

TASTING_FRAMEWORK: dict[str, Any] = {
    "visual": {
        "label": "外观",
        "fields": [
            {"key": "clarity", "label": "清澈度", "options": ["清澈", "轻微浑浊", "浑浊"]},
            {"key": "intensity", "label": "颜色浓度", "options": ["淡", "中", "深"]},
            {"key": "color", "label": "色调", "options": ["柠檬绿", "柠檬", "金黄", "琥珀", "宝石红", "石榴红", "砖红"]},
            {"key": "viscosity", "label": "酒液流动性", "options": ["轻盈", "中等", "黏稠"]},
        ],
        "note": "先看再闻：颜色浓度与色调提供品种、年龄与工艺的线索，但不能单独定论。",
    },
    "aroma": {
        "label": "香气",
        "fields": [
            {"key": "condition", "label": "状态", "options": ["干净", "有疑问", "明显缺陷"]},
            {"key": "intensity", "label": "强度", "options": ["弱", "中", "强"]},
            {"key": "primary", "label": "一类香气（果/花/植物）", "options": ["柑橘", "核果", "热带水果", "红色水果", "黑色水果", "花香", "草本", "青椒"]},
            {"key": "secondary", "label": "二类香气（发酵/工艺）", "options": ["酵母", "奶油", "橡木", "香草", "烟熏", "香料"]},
            {"key": "tertiary", "label": "三类香气（陈年）", "options": ["干果", "皮革", "烟草", "蘑菇", "蜂蜜", "坚果"]},
        ],
        "note": "区分一类（葡萄本身）、二类（发酵与陈酿）、三类（瓶中陈年）香气。",
    },
    "palate": {
        "label": "口感",
        "fields": [
            {"key": "sweetness", "label": "甜度", "options": ["干", "近乎干", "中甜", "甜"]},
            {"key": "acidity", "label": "酸度", "options": ["低", "中", "高"]},
            {"key": "tannin", "label": "单宁", "options": ["低", "中", "高"]},
            {"key": "alcohol", "label": "酒精度", "options": ["低", "中", "高"]},
            {"key": "body", "label": "酒体", "options": ["轻", "中", "饱满"]},
            {"key": "flavor_intensity", "label": "风味强度", "options": ["弱", "中", "强"]},
            {"key": "finish", "label": "余味", "options": ["短", "中", "长"]},
        ],
        "note": "口感是结构的总和：甜度、酸度、单宁、酒精与酒体相互平衡，不要孤立评价某一项。",
    },
    "conclusion": {
        "label": "综合判断",
        "fields": [
            {"key": "balance", "label": "平衡度", "options": ["失衡", "尚可", "平衡"]},
            {"key": "complexity", "label": "复杂度", "options": ["简单", "中等", "复杂"]},
            {"key": "typicity", "label": "典型性", "options": ["不典型", "尚可", "典型"]},
            {"key": "readiness", "label": "适饮状态", "options": ["太年轻", "适饮", "已过峰"]},
            {"key": "potential", "label": "陈年潜力", "options": ["尽早饮用", "3–5 年", "5 年以上"]},
        ],
        "note": "品质判断必须基于平衡、复杂度、典型性与余味，而不是价格或包装。",
    },
}


# ---------------------------------------------------------------------------
# Label reading checklist (human-assisted; no OCR claim)
# ---------------------------------------------------------------------------

LABEL_CHECKLIST: list[dict[str, str]] = [
    {
        "field": "酒庄 / 生产商",
        "what": "装瓶者名称，常见 'Mis en bouteille par…'、'Estate Bottled'、'Weingut'。",
        "caution": "酒庄名不等于酒款等级；大酒商也可能装瓶多个产区。",
    },
    {
        "field": "产区 / 法定等级",
        "what": "AOC/AOP、DOCG、DOC、AVA、VDP 等；产区越具体，法规约束通常越强。",
        "caution": "等级只说明法规归属，不直接等于品质高低。",
    },
    {
        "field": "葡萄品种",
        "what": "新世界常标品种；旧世界常以产区暗示品种（如夏布利=霞多丽）。",
        "caution": "混酿比例通常不强制标注；单一品种标签可能有法规容差。",
    },
    {
        "field": "年份",
        "what": "葡萄采收年份，影响成熟度与风格；无年份（NV）多见于起泡酒与加强酒。",
        "caution": "年份好坏因产区与酒庄而异，不存在全球统一的『好年份』。",
    },
    {
        "field": "酒精度",
        "what": "通常标为 % vol；也可反推成熟度与风格倾向。",
        "caution": "不同法规允许的标注误差不同；不能只凭酒精度判断品质。",
    },
    {
        "field": "容量与装瓶信息",
        "what": "750ml 为标准；'Grand Cru'、'Reserve' 等词在不同产区法律含义不同。",
        "caution": "'Reserve' 在部分新世界产区没有法定定义，不能当作品质保证。",
    },
    {
        "field": "过敏原与添加剂",
        "what": "常见 'Contains sulfites'；部分产区要求标注蛋/奶类澄清剂残留。",
        "caution": "亚硫酸盐标注是法规要求，不等于异常添加。",
    },
]


# ---------------------------------------------------------------------------
# Poetry layer — deterministic, grounded in actual attributes
# ---------------------------------------------------------------------------

def _aroma_phrase(c: dict[str, Any]) -> str | None:
    aromas = [a for a in (c.get("aroma") or []) if a]
    if not aromas:
        return None
    if len(aromas) == 1:
        return aromas[0]
    return "、".join(aromas[:3])


def poetic_lines(c: dict[str, Any]) -> dict[str, Any]:
    """Compose style-level poetic lines from real structure attributes only.

    The output is explicitly labelled as a stylistic evocation, not a tasting
    conclusion about a specific bottle. No winery history, vintage event or
    person is invented.
    """
    color = c.get("color")
    body = c.get("body")
    tannin = c.get("tannin")
    acidity = c.get("acidity")
    aroma = _aroma_phrase(c)
    name = c.get("name_zh") or c.get("name_en") or c.get("id")
    kind = "品种" if c.get("type") == "grape" else "产区"

    if color == "red":
        hue = "深宝石红" if body == "full" else "明亮的宝石红"
    elif color == "white":
        hue = "金黄" if body == "full" else "浅金"
    else:
        hue = "杯中"

    opening = f"{hue}的酒液，{BODY_ZH.get(body, '中等')}酒体"
    if aroma:
        opening += f"，{aroma}的香气在杯口展开"
    opening += "。"

    structure_bits = []
    if acidity:
        structure_bits.append({"low": "酸度圆润", "medium": "酸度适中", "high": "酸度清爽"}[acidity])
    if tannin and color == "red":
        structure_bits.append({"low": "单宁柔和", "medium": "单宁细致", "high": "单宁紧实"}[tannin])
    structure = "，".join(structure_bits)
    if structure:
        structure += "——结构不急着讨好你，却把余味留得很长。"

    closing = f"这是{name}作为{kind}的典型表达；具体这一瓶，还要等你开瓶后亲自确认。"

    one_line = f"{aroma + '，' if aroma else ''}{BODY_ZH.get(body, '中等')}酒体，{structure_bits[0] if structure_bits else '结构平衡'}。"

    paragraph = [opening]
    if structure:
        paragraph.append(structure)
    paragraph.append(closing)

    return {
        "one_line": one_line,
        "paragraph": paragraph,
        "basis": [b for b in [
            f"颜色：{COLOR_ZH.get(color, '未知')}" if color else None,
            f"酒体：{BODY_ZH.get(body, '未知')}" if body else None,
            f"香气：{aroma}" if aroma else None,
        ] if b],
        "scope_note": "风格化表达：仅基于候选的结构与香气数据，不是对该瓶酒的品鉴结论。",
    }


# ---------------------------------------------------------------------------
# Intent routing for the web entry box
# ---------------------------------------------------------------------------

_MODE_KEYWORDS: list[tuple[str, tuple[str, ...]]] = [
    ("service", ("醒酒", "醒", "温度", "杯", "侍酒", "开瓶", "保存", "存放", "酒标", "标签", "倒酒")),
    ("pairing", ("搭配", "配餐", "配什么", "吃什么", "菜", "牛排", "海鲜", "川菜", "辣", "甜点", "奶酪", "蘑菇", "油炸")),
    ("tasting", ("品鉴", "香气", "颜色", "单宁", "酸度", "余味", "盲品", "笔记")),
    ("poetry", ("诗", "文案", "描述", "写一段", "一句话", "故事", "表达")),
    ("cellar", ("酒窖", "收藏", "记录", "保存这瓶")),
    ("recommend", ("推荐", "选酒", "喝什么", "买什么", "适合", "预算")),
]

_FOOD_KEYWORDS: list[tuple[str, tuple[str, ...]]] = [
    ("red_meat", ("牛排", "羊", "红肉", "牛肉", "烧烤")),
    ("white_fish", ("鱼", "海鲜", "鲈鱼", "鳕鱼", "三文鱼")),
    ("shellfish", ("贝", "生蚝", "扇贝", "青口", "虾")),
    ("poultry", ("鸡", "鸭", "禽")),
    ("vegetarian", ("素", "蔬菜", "沙拉")),
    ("mushroom", ("蘑菇", "菌", "松露")),
    ("aged_cheese", ("奶酪", "芝士", "干酪")),
    ("creamy_sauce", ("奶油", "浓酱", "白酱")),
    ("fried_food", ("炸", "油条", "酥")),
    ("spicy", ("辣", "川菜", "湘菜", "咖喱")),
    ("dessert", ("甜点", "蛋糕", "甜品", "巧克力")),
    ("game", ("野味", "鹿肉", "野禽")),
]


def classify_intent(text: str) -> dict[str, Any]:
    """Route a natural-language request to a mode and extract prefills.

    Deterministic keyword parsing — this is intentionally *not* presented as
    an LLM. The UI discloses that it is local keyword routing.
    """
    raw = (text or "").strip()
    low = raw.lower()
    mode = "recommend"
    matched: list[str] = []

    for candidate_mode, keywords in _MODE_KEYWORDS:
        hits = [k for k in keywords if k in raw or k.lower() in low]
        if hits:
            mode = candidate_mode
            matched = hits
            break

    prefs: dict[str, str] = {}
    if any(k in raw for k in ("红葡萄酒", "红酒", "红的")) or "red wine" in low:
        prefs["color"] = "red"
    if any(k in raw for k in ("白葡萄酒", "白的")) or "white wine" in low:
        prefs["color"] = "white"
    if any(k in raw for k in ("轻盈", "轻酒体", "清淡")):
        prefs["body"] = "light"
    elif any(k in raw for k in ("饱满", "厚重", "浓郁", "重酒体")):
        prefs["body"] = "full"
    elif "中等" in raw:
        prefs["body"] = "medium"
    if any(k in raw for k in ("单宁柔和", "低单宁", "不涩")):
        prefs["tannin"] = "low"
    elif any(k in raw for k in ("单宁充沛", "高单宁", "有结构", "强劲")):
        prefs["tannin"] = "high"
    if any(k in raw for k in ("清爽", "高酸", "酸度高")):
        prefs["acidity"] = "high"
    elif any(k in raw for k in ("圆润", "低酸", "酸度低")):
        prefs["acidity"] = "low"

    for food_key, keywords in _FOOD_KEYWORDS:
        if any(k in raw for k in keywords):
            prefs["food"] = food_key
            break

    notes: list[str] = []
    if any(k in raw for k in ("预算", "多少钱", "价格", "便宜", "贵")):
        notes.append("候选库不含价格数据，无法按预算筛选；这里只能按风格匹配。")
    if any(k in raw for k in ("年份", "哪一年")):
        notes.append("候选库是品种/产区风格，不含具体年份；年份判断需要具体酒款资料。")

    return {
        "mode": mode,
        "matched": matched,
        "prefs": prefs,
        "notes": notes,
        "disclosure": "本地关键词解析，未接入大语言模型；结果用于跳转与预填，不构成专业结论。",
    }


# ---------------------------------------------------------------------------
# Six capability entries (R28)
#
# The AI Sommelier surface has six top-level capability entries. Five are
# delivered locally (deterministic rules or browser-local storage); one is the
# planned model-service lane (LLM dialogue / label OCR / cloud sync) and is
# explicitly not configured. The UI renders these entries from the exported
# payload so labels and status can never drift from the Python source.
# ---------------------------------------------------------------------------

SOMMELIER_CAPABILITIES: list[dict[str, Any]] = [
    {
        "id": "recommend",
        "label": "智能选酒推荐",
        "summary": "按颜色、酒体、单宁、酸度与食物结构匹配品种/产区风格，并展开四字段推荐解释。",
        "status": "delivered",
        "status_label": "已交付 · 本地规则引擎",
        "engine": "rules",
        "engine_label": "本地确定性规则引擎",
        "availability": "离线可用",
        "modes": ["recommend"],
        "features": ["五维结构打分（权重公开）", "推荐解释：数据来源 / 规则 / 置信度 / 缺口", "同分多样性展开"],
        "limits": ["候选为品种/产区风格级数据，不含具体酒款、年份、价格、评分或奖项。"],
    },
    {
        "id": "pairing",
        "label": "餐酒搭配实验室",
        "summary": "从菜的结构类型出发，用酸度、单宁、酒体、甜度的化学与口感机制匹配并说明冲突。",
        "status": "delivered",
        "status_label": "已交付 · 本地规则引擎",
        "engine": "rules",
        "engine_label": "本地确定性规则引擎",
        "availability": "离线可用",
        "modes": ["pairing"],
        "features": ["12 类食物结构", "匹配 / 冲突机制说明", "候选结构适配排序"],
        "limits": ["不覆盖具体菜谱的调味、烹饪方式与个人耐受差异。"],
    },
    {
        "id": "service-tasting",
        "label": "侍酒与品鉴",
        "summary": "风格级温度、杯型、醒酒与开瓶后建议；四段 21 字段品鉴框架与本机品鉴笔记。",
        "status": "delivered",
        "status_label": "已交付 · 本地规则引擎",
        "engine": "rules",
        "engine_label": "本地确定性规则引擎",
        "availability": "离线可用",
        "modes": ["service", "tasting"],
        "features": ["侍酒建议带理由与边界", "醒酒时间不按年份机械推算", "品鉴笔记仅存本机"],
        "limits": ["风格级建议，不判断具体瓶中状态；品鉴记录不上传、不云同步。"],
    },
    {
        "id": "poetry",
        "label": "诗酒表达",
        "summary": "只从候选真实结构与香气属性取词，并明确标注风格化表达、不是品鉴结论。",
        "status": "delivered",
        "status_label": "已交付 · 本地规则引擎",
        "engine": "rules",
        "engine_label": "本地确定性规则引擎",
        "availability": "离线可用",
        "modes": ["poetry"],
        "features": ["属性取词与依据列出", "禁用空泛套话", "非品鉴结论声明"],
        "limits": ["模板化生成，不宣称原创诗句或对具体酒款的品鉴判断。"],
    },
    {
        "id": "cellar-label-academy",
        "label": "酒窖、酒标与学院",
        "summary": "本机酒窖与品鉴记录（localStorage）；酒标人工核对清单与三档可信度；学习路径与边界。",
        "status": "delivered",
        "status_label": "已交付 · 本机能力",
        "engine": "local",
        "engine_label": "本机浏览器能力（无后端）",
        "availability": "本机可用",
        "modes": ["cellar", "label", "academy"],
        "features": ["酒窖/品鉴本机存储", "酒标人工核对清单（无 OCR）", "14 个学习模块路径"],
        "limits": ["无账户与云同步；酒标照片自动识别未配置模型服务，不假装识别成功。"],
    },
    {
        "id": "model-dialogue",
        "label": "自然语言对话与酒标识别",
        "summary": "规划中的大语言模型自由对话、酒标照片 OCR / 视觉识别与云同步。",
        "status": "planned",
        "status_label": "规划中 · 模型对话",
        "engine": "model",
        "engine_label": "规划中模型服务（当前未配置）",
        "availability": "当前不可用",
        "modes": [],
        "features": ["大语言模型多轮对话", "酒标照片 OCR / 视觉识别", "账户与云端同步"],
        "limits": ["无后端与模型服务配置；密钥管理、成本控制与隐私设计待完成。", "当前仅提供本地关键词路由跳转与人工酒标清单，不提供假的对话或识别结果。"],
    },
]

# ---------------------------------------------------------------------------
# Payload builder
# ---------------------------------------------------------------------------

def build_advice_payload(candidates: list[dict[str, Any]]) -> dict[str, Any]:
    """Build the static advice payload consumed by the site and the Skill.

    Serving advice is exported as compact codes (temperature range + short
    keys); `SERVING_TEXT` holds the human-readable strings once. Poetry is
    exported per candidate because it composes actual aroma/structure words.
    """
    serving: dict[str, Any] = {}
    poetry: dict[str, Any] = {}
    for c in candidates:
        cid = c.get("id")
        if not cid:
            continue
        serving[cid] = compact_serving(c)
        lines = poetic_lines(c)
        poetry[cid] = {
            "one_line": lines["one_line"],
            "paragraph": lines["paragraph"],
            "basis": lines["basis"],
        }

    return {
        "version": 1,
        "generated_from": "pipelines/sommelier/advisor.py",
        "scope": "style-level advice for grape varieties and appellations; not per-bottle",
        "serving_text": SERVING_TEXT,
        "serving": serving,
        "poetry": poetry,
        "poetry_scope_note": "风格化表达：仅基于候选的结构与香气数据，不是对该瓶酒的品鉴结论。",
        "serving_scope_note": "以上为风格级建议，不是对某一瓶酒的适饮判断；实际状态需开瓶后确认。",
        "pairing_principles": PAIRING_PRINCIPLES,
        "tasting_framework": TASTING_FRAMEWORK,
        "label_checklist": LABEL_CHECKLIST,
        "capabilities": SOMMELIER_CAPABILITIES,
        "recommendation_explanation": EXPLANATION_META,
    }
