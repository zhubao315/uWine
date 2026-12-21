"""AI Sommelier recommendation engine.

Rule-based wine recommendation using uWine's seed data. Scores candidate
wines against user preferences across transparent dimensions:
- Body (light / medium / full)
- Tannin (low / medium / high)
- Acidity (low / medium / high)
- Food pairing compatibility (chemistry-driven: tannin-protein, acid-fat)

Design principles:
- Pure rule-based scoring — no ML, fully explainable.
- No fabricated facts. We only score on attributes that actually exist in the
  seed data. Where a dimension is unknown for a candidate we treat it as
  neutral (0.5) rather than inventing a value.
- Grape varieties are the primary recommendation unit (they carry real
  body/tannin/acidity). Appellations inherit their style profile from their
  signature grapes, never from invented price tiers.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
SEED_DIR = ROOT / "data" / "seed"

# Chinese flavor descriptors → normalized level. Order matters: check the
# more specific tokens first.
_LEVEL_MAP = {
    "light": ["轻盈", "清淡", "轻", "light", " delicate"],
    "full": ["饱满", "厚重", "浓郁", "重", "full", "bold"],
    "high": ["高", "强劲", "紧实", "脆爽", "清爽", "high", "firm"],
    "low": ["低", "柔和", "圆润", "顺滑", "low", "soft"],
}


def _normalize_level(value: str | None, *, kind: str) -> str:
    """Normalize a free-text descriptor to light/medium/full or low/high.

    `kind` selects which target scale applies: 'body' → light|medium|full,
    anything else → low|medium|high. Defaults to the middle when unknown so
    we never fabricate an extreme.
    """
    if not value:
        return "medium"
    text = str(value).lower()

    # Explicit high/low tokens first (for tannin/acidity scales).
    for token in _LEVEL_MAP["high"]:
        if token.strip() and token.strip().lower() in text:
            if kind == "body":
                return "full"
            return "high"
    for token in _LEVEL_MAP["low"]:
        if token.strip() and token.strip().lower() in text:
            if kind == "body":
                return "light"
            return "low"

    # Body-specific light/full check.
    if kind == "body":
        for token in _LEVEL_MAP["light"]:
            if token.strip() and token.strip().lower() in text:
                return "light"
        for token in _LEVEL_MAP["full"]:
            if token.strip() and token.strip().lower() in text:
                return "full"

    # "中至重"/"中等" → medium.
    return "medium"


def load_grape_data() -> list[dict[str, Any]]:
    """Load grape variety data from seed files (varieties key)."""
    grapes: list[dict[str, Any]] = []

    main_path = SEED_DIR / "grapes.json"
    if main_path.exists():
        data = json.loads(main_path.read_text(encoding="utf-8"))
        grapes.extend(data.get("varieties", []) or data.get("entities", []))

    for path in sorted(SEED_DIR.glob("grapes-*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        items = (
            data.get("varieties")
            or data.get("entities")
            or data.get("grapes")
            or []
        )
        grapes.extend(items)

    return grapes


def load_appellation_data() -> list[dict[str, Any]]:
    """Load appellation/region data from seed files (entities key)."""
    appellations: list[dict[str, Any]] = []
    for path in sorted(SEED_DIR.glob("appellations-*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        appellations.extend(data.get("entities", []))
    return appellations


def _grape_name(variety: dict[str, Any]) -> tuple[str | None, str | None]:
    """Return (zh, en) for a grape variety regardless of nesting."""
    name = variety.get("name")
    if isinstance(name, dict):
        return name.get("zh"), name.get("en")
    return variety.get("zh"), variety.get("en")


def _flavor(variety: dict[str, Any]) -> dict[str, Any]:
    """Return the flavor sub-dict (grapes nest body/tannin/acidity there)."""
    flavor = variety.get("flavor")
    return flavor if isinstance(flavor, dict) else {}


def build_grape_profiles() -> list[dict[str, Any]]:
    """Build normalized recommendation profiles from grape varieties."""
    profiles: list[dict[str, Any]] = []
    seen: set[str] = set()

    for variety in load_grape_data():
        vid = variety.get("id")
        if not vid or vid in seen:
            continue
        seen.add(vid)

        zh, en = _grape_name(variety)
        flavor = _flavor(variety)

        color = (variety.get("color") or "").lower()
        profiles.append(
            {
                "id": vid,
                "name_zh": zh,
                "name_en": en,
                "type": "grape",
                "color": color,
                "body": _normalize_level(flavor.get("body"), kind="body"),
                "tannin": _normalize_level(flavor.get("tannin"), kind="tannin"),
                "acidity": _normalize_level(flavor.get("acidity"), kind="acidity"),
                # Table wines from these varieties are dry by default; we do not
                # invent sweetness beyond what the data states.
                "sweetness": "dry",
                "aroma": flavor.get("aroma", []) or [],
                "typical_regions": variety.get("typical_regions", []) or [],
                "food_pairings": _derive_pairings(
                    _normalize_level(flavor.get("tannin"), kind="tannin"),
                    _normalize_level(flavor.get("acidity"), kind="acidity"),
                    color,
                ),
            }
        )

    return profiles


def build_appellation_profiles() -> list[dict[str, Any]]:
    """Build appellation profiles that inherit style from signature grapes."""
    grape_index = load_grape_data_id_map()
    profiles: list[dict[str, Any]] = []

    for app in load_appellation_data():
        aid = app.get("id")
        if not aid:
            continue

        zh, en = _grape_name(app)
        attrs = app.get("attributes", {}) or {}
        sig_grapes = attrs.get("grapes", []) or []
        styles = attrs.get("styles", []) or []

        # Inherit body/tannin/acidity from the first signature grape we can
        # resolve. If none resolve, leave them None (scored neutral).
        body = tannin = acidity = None
        color = ""
        for sg in sig_grapes:
            sg_en = (sg.get("en") or "") if isinstance(sg, dict) else str(sg)
            match = _match_grape_by_name(sg_en, grape_index)
            if match:
                body = match["body"]
                tannin = match["tannin"]
                acidity = match["acidity"]
                color = match.get("color", "")
                break

        # Sweetness defaults to dry; curated style tags that explicitly denote
        # sweet/fortified wines mark the appellation as sweet, so dessert-
        # pairing logic doesn't mislabel e.g. Samos VDN or Porto as dry.
        styles_text = " ".join(str(s) for s in styles).lower()
        sweetness = (
            "sweet"
            if any(k in styles_text for k in ("甜", "doux", "vdn", "liastos", "straw"))
            else "dry"
        )

        profiles.append(
            {
                "id": aid,
                "name_zh": zh,
                "name_en": en,
                "type": "appellation",
                "color": color,
                "body": body,
                "tannin": tannin,
                "acidity": acidity,
                "sweetness": sweetness,
                "signature_grapes": [
                    (sg.get("zh") or sg.get("en")) if isinstance(sg, dict) else str(sg)
                    for sg in sig_grapes[:5]
                ],
                "styles": styles[:3],
                "food_pairings": _derive_pairings(tannin, acidity, color)
                if tannin or acidity
                else [],
            }
        )

    return profiles


def load_grape_data_id_map() -> dict[str, Any]:
    """Return grape varieties keyed by id (for appellation signature lookup)."""
    index: dict[str, Any] = {}
    for variety in load_grape_data():
        vid = variety.get("id")
        if vid:
            index[vid] = variety
    return index


def _normalize_grape_name(name: str) -> str:
    """Normalize a grape name for matching.

    Strips parenthetical qualifiers (both ASCII and CJK brackets, e.g.
    'Shiraz（澳洲语境）' -> 'shiraz'), lowercases, and collapses whitespace.
    Also resolves common alias spellings that differ from the canonical seed
    name (Shiraz=Syrah, Garnacha=Grenache, etc.) — but only where the alias is
    a documented synonym in the seed data or an widely-established equivalent;
    never invents relationships.
    """
    if not name:
        return ""
    # Strip parenthetical content: (xxx), （xxx）, [xxx], 【xxx】
    cleaned = re.sub(r'\s*[（(【\[][^\u4e00-\u9fff）)】\]]*[）)】\]]\s*$', '', name.strip())
    cleaned = re.sub(r'\s*[（(【\[][^\u4e00-\u9fff）)】\]]*[）)】\]]', '', cleaned)
    # The two regexes above deliberately skip CJK content; strip CJK-annotated
    # parentheticals too so 'Alvarinho（葡萄牙语境）' normalizes to 'alvarinho'
    # (the docstring's documented intent). Before this, CJK annotations survived
    # normalization and synonym matches like alvarinho/aragonez/pinot grigio
    # silently failed against their canonical seed entries.
    cleaned = re.sub(r'[（(【\[][^\u4e00-\u9fff）)】\]]*[\u4e00-\u9fff][^）)】\]]*[）)】\]]', '', cleaned)
    cleaned = re.sub(r'\s+', ' ', cleaned).strip().lower()
    # Established aliases (documented in seed synonyms or universally equivalent)
    ALIASES = {
        'shiraz': 'syrah',
        'garnacha': 'grenache',
        'grenache noir': 'grenache',
        'ciscava': 'albarino',
        'albainhada': 'albarino',
    }
    return ALIASES.get(cleaned, cleaned)


def _match_grape_by_name(name_en: str, grape_index: dict[str, Any]) -> dict[str, Any] | None:
    """Resolve a signature-grape name to a full profile via the grape index.

    Matches against the canonical English name AND the seed's synonyms field
    (normalized). Before this, 27 appellations failed to inherit structure from
    their signature grapes because names like 'Shiraz' or 'Spätburgunder' only
    appeared in synonyms, not the canonical `en` field.
    """
    if not name_en:
        return None
    target = _normalize_grape_name(name_en)
    if not target:
        return None
    for vid, variety in grape_index.items():
        _, en = _grape_name(variety)
        candidates = {target}
        if en:
            candidates.add(_normalize_grape_name(en))
        # Also check synonyms field
        for syn in variety.get('synonyms', []) or []:
            if isinstance(syn, str):
                candidates.add(_normalize_grape_name(syn))
        # Match if the target equals canonical name or any synonym
        if en and _normalize_grape_name(en) == target:
            flavor = _flavor(variety)
            return {
                "body": _normalize_level(flavor.get("body"), kind="body"),
                "tannin": _normalize_level(flavor.get("tannin"), kind="tannin"),
                "acidity": _normalize_level(flavor.get("acidity"), kind="acidity"),
                "color": (variety.get("color") or "").lower(),
            }
        # Synonym match: any synonym normalizes to target
        for syn in variety.get('synonyms', []) or []:
            if isinstance(syn, str) and _normalize_grape_name(syn) == target:
                flavor = _flavor(variety)
                return {
                    "body": _normalize_level(flavor.get("body"), kind="body"),
                    "tannin": _normalize_level(flavor.get("tannin"), kind="tannin"),
                    "acidity": _normalize_level(flavor.get("acidity"), kind="acidity"),
                    "color": (variety.get("color") or "").lower(),
                }
    return None


def _derive_pairings(tannin: str | None, acidity: str | None, color: str) -> list[str]:
    """Derive food-pairing tags from tannin/acidity/color chemistry.

    Grounded in standard pairing principles (tannin binds protein/fat, acid
    cuts fat and lifts delicate flavors). We only emit categories we can justify
    from the structure — never a fabricated specific dish list.
    """
    pairings: set[str] = set()

    if tannin == "high":
        pairings.update({"red_meat", "game", "aged_cheese"})
    elif tannin == "medium":
        pairings.update({"red_meat", "poultry", "mushroom"})
    elif tannin == "low":
        pairings.update({"white_fish", "vegetarian"})

    if acidity == "high":
        pairings.update({"shellfish", "fried_food", "creamy_sauce"})

    if color in ("white", "pink") or (not color and acidity == "high"):
        # Rosé shares white-wine pairing territory (light proteins, spicy food).
        pairings.add("white_fish")

    return sorted(pairings)


def load_wine_database() -> list[dict[str, Any]]:
    """Load the full candidate database (grapes + appellations)."""
    return build_grape_profiles() + build_appellation_profiles()


# ---------------------------------------------------------------------------
# Scoring
# ---------------------------------------------------------------------------

_BODY_ORDER = {"light": 0, "medium": 1, "full": 2}
_LEVEL_ORDER = {"low": 0, "medium": 1, "high": 2}

# Scoring weights and dimension registry — single source of truth for both
# the numeric score and the exported explanation metadata. The client mirrors
# this table (apps/site/src/lib/sommelier-explain.ts + SommelierApp.tsx).
SCORING_WEIGHTS: dict[str, float] = {
    "body_match": 0.30,
    "tannin_match": 0.20,
    "acidity_match": 0.15,
    "sweetness_match": 0.10,
    "food_pairing": 0.25,
}

SCORING_DIMENSIONS: list[dict[str, Any]] = [
    {"key": "body_match", "label": "酒体", "field": "body", "pref_key": "body"},
    {"key": "tannin_match", "label": "单宁", "field": "tannin", "pref_key": "tannin"},
    {"key": "acidity_match", "label": "酸度", "field": "acidity", "pref_key": "acidity"},
    {"key": "sweetness_match", "label": "甜度", "field": "sweetness", "pref_key": "sweetness"},
    {"key": "food_pairing", "label": "食物搭配", "field": "food_pairings", "pref_key": "food_pairing"},
]

_VALUE_ZH: dict[str, dict[str, str]] = {
    "body": {"light": "轻盈", "medium": "中等", "full": "饱满"},
    "tannin": {"low": "柔和", "medium": "适中", "high": "充沛"},
    "acidity": {"low": "圆润", "medium": "适中", "high": "清爽"},
    "sweetness": {"dry": "干型", "off-dry": "半干", "sweet": "甜型"},
}

_FOOD_ZH: dict[str, str] = {
    "red_meat": "红肉",
    "white_fish": "白肉/海鲜",
    "shellfish": "贝类",
    "poultry": "禽类",
    "vegetarian": "素食",
    "mushroom": "蘑菇",
    "aged_cheese": "陈年奶酪",
    "creamy_sauce": "奶油酱汁",
    "fried_food": "油炸食物",
    "spicy": "辛辣",
    "dessert": "甜点",
    "game": "野味",
}

# Explanation metadata exported inside sommelier-advice.json. Keeps labels,
# thresholds and caveats in one place so Python and TypeScript output the same
# explanation strings (see tests/test_sommelier_r28.py and the Node test).
EXPLANATION_META: dict[str, Any] = {
    "dimensions": [
        {
            "key": dim["key"],
            "label": dim["label"],
            "field": dim["field"],
            "pref_key": dim["pref_key"],
            "weight": SCORING_WEIGHTS[dim["key"]],
        }
        for dim in SCORING_DIMENSIONS
    ],
    "confidence": {
        "formula": "0.6 × (有数据维度 / 5) + 0.4 × (已选偏好 / 5)",
        "thresholds": {"high": 0.80, "medium": 0.65},
        "labels": {"high": "高", "medium": "中", "low": "低"},
        "disclosure": "置信度只表示匹配依据的充分度（候选数据完整度 60% + 已选偏好覆盖 40%），不是酒款品质评分，也不是统计概率。",
    },
    "data_sources": {
        "grape": {
            "label": "uWine 葡萄品种档案",
            "path": "data/seed/grapes.json / grapes-*.json",
            "fields": ["color", "body", "tannin", "acidity", "food_pairings"],
        },
        "appellation": {
            "label": "uWine 产区档案（结构继承自代表品种）",
            "path": "data/seed/appellations-*.json",
            "fields": ["attributes.grapes", "attributes.styles", "color", "body", "tannin", "acidity", "food_pairings"],
        },
    },
    "status_labels": {
        "matched": "匹配",
        "partial": "部分接近",
        "mismatch": "不一致",
        "neutral-unselected": "未选偏好（中性）",
        "neutral-missing": "数据缺口（中性）",
    },
    "value_labels": _VALUE_ZH,
    "food_labels": _FOOD_ZH,
    "source_caveat": "候选库为品种/产区风格级数据，不含具体酒款、年份、价格、评分或奖项。",
    "global_gaps": [
        "候选库不含具体酒款、年份、价格、评分或奖项，未参与本次匹配。",
        "推荐由本地确定性规则生成，未接入大语言模型或外部数据源。",
        "匹配度只表示与所选偏好的结构一致程度，不代表酒款品质或性价比。",
    ],
}


def _body_score(wine_body: str | None, preferred: str) -> float:
    if not wine_body or not preferred:
        return 0.5
    diff = abs(_BODY_ORDER.get(wine_body, 1) - _BODY_ORDER.get(preferred, 1))
    return max(0.0, 1.0 - diff * 0.5)


def _level_score(wine_level: str | None, preferred: str) -> float:
    """Score a low/medium/high dimension (tannin, acidity)."""
    if not wine_level or not preferred:
        return 0.5
    diff = abs(_LEVEL_ORDER.get(wine_level, 1) - _LEVEL_ORDER.get(preferred, 1))
    return max(0.0, 1.0 - diff * 0.5)


def _sweetness_score(wine_sweet: str | None, preferred: str) -> float:
    if not wine_sweet or not preferred:
        return 0.5
    if wine_sweet == preferred:
        return 1.0
    if "off-dry" in (wine_sweet, preferred):
        return 0.7
    return 0.3


def _food_pairing_score(wine_pairings: list[str], preferred: str) -> float:
    if not wine_pairings or not preferred:
        return 0.5
    if preferred in wine_pairings:
        return 1.0
    related = {
        "red_meat": {"beef", "lamb", "venison", "game"},
        "white_fish": {"seafood", "shellfish", "salmon"},
        "poultry": {"chicken", "duck", "turkey"},
        "vegetarian": {"vegetables", "mushroom", "cheese"},
    }
    preferred_set = related.get(preferred, set())
    for pairing in wine_pairings:
        if pairing in preferred_set or any(c in pairing for c in preferred_set):
            return 0.8
    return 0.3


def resolve_weights(weights: dict[str, float] | None = None) -> dict[str, float]:
    """Return the effective scoring weights (copy when using defaults)."""
    if weights is None:
        return dict(SCORING_WEIGHTS)
    return dict(weights)


def score_dimensions(
    wine: dict[str, Any],
    preferences: dict[str, Any],
) -> dict[str, float]:
    """Per-dimension scores in [0, 1]. Unselected/missing dimensions are 0.5."""
    scores: dict[str, float] = {}
    if preferences.get("body"):
        scores["body_match"] = _body_score(wine.get("body"), preferences["body"])
    else:
        scores["body_match"] = 0.5

    if preferences.get("tannin"):
        scores["tannin_match"] = _level_score(wine.get("tannin"), preferences["tannin"])
    else:
        scores["tannin_match"] = 0.5

    if preferences.get("acidity"):
        scores["acidity_match"] = _level_score(wine.get("acidity"), preferences["acidity"])
    else:
        scores["acidity_match"] = 0.5

    if preferences.get("sweetness"):
        scores["sweetness_match"] = _sweetness_score(wine.get("sweetness"), preferences["sweetness"])
    else:
        scores["sweetness_match"] = 0.5

    if preferences.get("food_pairing"):
        scores["food_pairing"] = _food_pairing_score(
            wine.get("food_pairings", []), preferences["food_pairing"]
        )
    else:
        scores["food_pairing"] = 0.5
    return scores


def calculate_composite_score(
    wine: dict[str, Any],
    preferences: dict[str, Any],
    weights: dict[str, float] | None = None,
) -> float:
    """Weighted composite score in [0, 1]."""
    weights = resolve_weights(weights)
    scores = score_dimensions(wine, preferences)
    composite = sum(scores[dim] * weights[dim] for dim in weights)
    return round(composite, 3)


def _dimension_known(wine: dict[str, Any], field: str) -> bool:
    value = wine.get(field)
    if isinstance(value, list):
        return len(value) > 0
    return value not in (None, "")


def _display_value(field: str, value: Any) -> str:
    if value in (None, "", []):
        return "无数据"
    if field == "food_pairings":
        if isinstance(value, list):
            return "、".join(_FOOD_ZH.get(str(v), str(v)) for v in value)
        return _FOOD_ZH.get(str(value), str(value))
    return _VALUE_ZH.get(field, {}).get(str(value), str(value))


def build_recommendation_explanation(
    wine: dict[str, Any],
    preferences: dict[str, Any],
    weights: dict[str, float] | None = None,
) -> dict[str, Any]:
    """Structured explanation for one recommendation.

    Four explicit fields required by the product brief:
    - data_source: where the candidate fields came from + caveat
    - rules: per-dimension rule trace (weight, preference, actual, score, text)
    - confidence: basis-sufficiency label from a disclosed deterministic formula
    - gaps: missing candidate data / unselected preference dimensions
    """
    weights = resolve_weights(weights)
    scores = score_dimensions(wine, preferences)
    rules: list[dict[str, Any]] = []
    gaps: list[str] = []

    for dim in SCORING_DIMENSIONS:
        key = dim["key"]
        label = dim["label"]
        field = dim["field"]
        pref_key = dim["pref_key"]
        weight = float(weights.get(key, SCORING_WEIGHTS[key]))
        pct = int(round(weight * 100))
        preferred = preferences.get(pref_key)
        if preferred in (None, ""):
            preferred = None
        actual = wine.get(field)
        known = _dimension_known(wine, field)
        score = round(float(scores.get(key, 0.5)), 3)

        if preferred is None:
            status = "neutral-unselected"
            text = f"{label}：未选择偏好，按中性 0.50 × 权重 {pct}%（未参与区分）"
            gaps.append(f"{label}：未选择偏好，该维度按中性 0.50 处理。")
        elif not known:
            status = "neutral-missing"
            text = f"{label}：候选缺少该字段，按中性 0.50 × 权重 {pct}%（数据缺口）"
            gaps.append(f"{label}：候选缺少数据（缺口），该维度按中性 0.50 处理。")
        else:
            actual_zh = _display_value(field, actual)
            pref_zh = _display_value(field, preferred)
            if score >= 0.99:
                status = "matched"
                text = f"{label}：{actual_zh}，匹配偏好「{pref_zh}」，得分 {score:.2f} × 权重 {pct}%"
            elif score >= 0.5:
                status = "partial"
                text = f"{label}：{actual_zh}，与偏好「{pref_zh}」部分接近，得分 {score:.2f} × 权重 {pct}%"
            else:
                status = "mismatch"
                text = f"{label}：{actual_zh}，与偏好「{pref_zh}」不一致，得分 {score:.2f} × 权重 {pct}%"

        rules.append(
            {
                "dimension": key,
                "label": label,
                "weight": weight,
                "preferred": preferred,
                "actual": actual if known else None,
                "score": score,
                "status": status,
                "text": text,
            }
        )

    known_count = sum(1 for dim in SCORING_DIMENSIONS if _dimension_known(wine, dim["field"]))
    selected_count = sum(
        1 for dim in SCORING_DIMENSIONS if preferences.get(dim["pref_key"]) not in (None, "")
    )
    confidence_score = round(0.6 * (known_count / 5) + 0.4 * (selected_count / 5), 3)
    thresholds = EXPLANATION_META["confidence"]["thresholds"]
    if confidence_score >= thresholds["high"]:
        level = "high"
    elif confidence_score >= thresholds["medium"]:
        level = "medium"
    else:
        level = "low"

    kind = "appellation" if wine.get("type") == "appellation" else "grape"
    source = EXPLANATION_META["data_sources"][kind]

    return {
        "data_source": {
            "kind": kind,
            "label": source["label"],
            "path": source["path"],
            "fields": list(source["fields"]),
            "caveat": EXPLANATION_META["source_caveat"],
        },
        "rules": rules,
        "confidence": {
            "level": level,
            "label": EXPLANATION_META["confidence"]["labels"][level],
            "score": confidence_score,
            "known_dimensions": known_count,
            "selected_dimensions": selected_count,
            "total_dimensions": 5,
            "basis": f"数据完整度 {known_count}/5 · 已选偏好 {selected_count}/5 · 置信度 {confidence_score:.2f}",
            "disclosure": EXPLANATION_META["confidence"]["disclosure"],
        },
        "gaps": gaps,
        "global_gaps": list(EXPLANATION_META["global_gaps"]),
    }


def generate_recommendation_reasons(
    wine: dict[str, Any],
    preferences: dict[str, Any],
) -> list[str]:
    """Human-readable reasons grounded in the actual matched attributes."""
    reasons: list[str] = []

    body_zh = {"light": "轻盈", "medium": "中等", "full": "饱满"}
    if "body" in preferences and wine.get("body") == preferences["body"]:
        reasons.append(f"酒体{body_zh.get(wine['body'], '')}，符合偏好")

    tannin_zh = {"low": "单宁柔和", "medium": "单宁适中", "high": "单宁充沛"}
    if "tannin" in preferences and wine.get("tannin") == preferences["tannin"]:
        reasons.append(tannin_zh.get(wine["tannin"], ""))

    acidity_zh = {"low": "酸度圆润", "medium": "酸度适中", "high": "酸度清爽"}
    if "acidity" in preferences and wine.get("acidity") == preferences["acidity"]:
        reasons.append(acidity_zh.get(wine["acidity"], ""))

    food_zh = {
        "red_meat": "红肉",
        "white_fish": "白肉/海鲜",
        "poultry": "禽类",
        "vegetarian": "素食",
        "shellfish": "贝类",
    }
    if "food_pairing" in preferences:
        pairings = wine.get("food_pairings", [])
        if preferences["food_pairing"] in pairings:
            reasons.append(f"适合搭配{food_zh.get(preferences['food_pairing'], '')}")

    # Appellations: mention signature grapes for context.
    if wine.get("type") == "appellation" and wine.get("signature_grapes"):
        reasons.append("代表品种：" + "、".join(wine["signature_grapes"][:3]))

    if not reasons:
        reasons.append("基于结构特征的综合匹配")

    return reasons[:4]


def recommend_wines(
    preferences: dict[str, Any],
    wine_database: list[dict[str, Any]] | None = None,
    top_n: int = 5,
    weights: dict[str, float] | None = None,
    *,
    color: str | None = None,
) -> list[dict[str, Any]]:
    """Rank candidates against preferences; return top_n with score+reasons.

    Args:
        preferences: keys like body/tannin/acidity/sweetness/food_pairing.
        wine_database: pre-loaded DB (loads from seed if None).
        top_n: how many to return.
        weights: custom scoring weights.
        color: optional filter — 'red' or 'white'.
    """
    if wine_database is None:
        wine_database = load_wine_database()

    candidates = wine_database
    if color:
        filtered = [w for w in candidates if w.get("color") == color]
        # Only filter if we actually have colored candidates; else keep all.
        if filtered:
            candidates = filtered

    scored = []
    for wine in candidates:
        score = calculate_composite_score(wine, preferences, weights)
        reasons = generate_recommendation_reasons(wine, preferences)
        scored.append({"wine": wine, "score": score, "reasons": reasons})

    # Sort by score desc, then prefer grapes over appellations on ties so the
    # most information-rich candidates lead.
    type_rank = {"grape": 0, "appellation": 1}
    scored.sort(
        key=lambda x: (-x["score"], type_rank.get(x["wine"].get("type"), 9))
    )

    # Diversity pass: when many candidates tie at the top (common when a
    # color+structure filter narrows the field), spread the selection across
    # distinct acidity profiles so the user sees range, not clones. We never
    # drop a higher-scored item in favour of a lower one — only reorder within
    # equal scores to avoid repeating the same structural signature.
    if top_n > 1:
        scored = _diversify_ties(scored, top_n)

    selected = scored[:top_n]
    for item in selected:
        item["explanation"] = build_recommendation_explanation(
            item["wine"], preferences, weights
        )
    return selected


def _diversify_ties(
    scored: list[dict[str, Any]], top_n: int
) -> list[dict[str, Any]]:
    """Reorder equal-score candidates to surface structural variety.

    Groups by (body, tannin, acidity). Within a score band, we round-robin
    across distinct structural signatures so the top-N spans more of the
    flavour space. Higher scores always stay above lower ones.
    """
    # Bucket by rounded score (tolerance 0.02) to treat near-equals as ties.
    bands: list[list[dict[str, Any]]] = []
    for item in scored:
        placed = False
        for band in bands:
            if abs(band[0]["score"] - item["score"]) < 0.02:
                band.append(item)
                placed = True
                break
        if not placed:
            bands.append([item])

    result: list[dict[str, Any]] = []
    for band in bands:
        # Group within the band by structural signature.
        sig_groups: dict[tuple, list[dict[str, Any]]] = {}
        for item in band:
            w = item["wine"]
            sig = (w.get("body"), w.get("tannin"), w.get("acidity"))
            sig_groups.setdefault(sig, []).append(item)

        # Round-robin across signatures to interleave variety.
        sig_order = list(sig_groups.values())
        idx = 0
        while len(result) < top_n and any(len(g) > idx for g in sig_order):
            for group in sig_order:
                if idx < len(group):
                    result.append(group[idx])
                    if len(result) >= top_n:
                        break
            idx += 1

    # If we somehow produced fewer than available, append the remainder.
    if len(result) < len(scored):
        seen = {id(x) for x in result}
        for item in scored:
            if id(item) not in seen:
                result.append(item)

    return result


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="AI Sommelier recommendation engine")
    parser.add_argument("--body", choices=["light", "medium", "full"], help="Preferred body")
    parser.add_argument("--tannin", choices=["low", "medium", "high"], help="Preferred tannin")
    parser.add_argument("--acidity", choices=["low", "medium", "high"], help="Preferred acidity")
    parser.add_argument("--sweetness", choices=["dry", "off-dry", "sweet"], default="dry")
    parser.add_argument("--food", help="red_meat, white_fish, poultry, vegetarian, shellfish")
    parser.add_argument("--color", choices=["red", "white"], help="Filter by wine color")
    parser.add_argument("--top", type=int, default=5)

    args = parser.parse_args()

    preferences: dict[str, Any] = {}
    if args.body:
        preferences["body"] = args.body
    if args.tannin:
        preferences["tannin"] = args.tannin
    if args.acidity:
        preferences["acidity"] = args.acidity
    if args.sweetness:
        preferences["sweetness"] = args.sweetness
    if args.food:
        preferences["food_pairing"] = args.food

    wines = load_wine_database()
    print(f"Loaded {len(wines)} candidates\n")

    recs = recommend_wines(preferences, wines, top_n=args.top, color=args.color)
    for i, rec in enumerate(recs, 1):
        w = rec["wine"]
        label = w.get("name_zh") or w.get("name_en") or w.get("id")
        print(f"{i}. {label} [{w.get('type')}] — score {rec['score']}")
        if w.get("body"):
            print(f"   body={w['body']} tannin={w.get('tannin')} acidity={w.get('acidity')}")
        print(f"   {'; '.join(rec['reasons'])}\n")