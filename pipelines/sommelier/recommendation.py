"""AI Sommelier recommendation engine.

Rule-based wine recommendation system using uWine's seed data.
Scores wines based on user preferences across multiple dimensions:
- Body (light/medium/full)
- Sweetness (dry/off-dry/sweet)
- Acidity (low/medium/high)
- Price range
- Food pairing compatibility
- Occasion suitability

No ML/AI - pure rule-based scoring for transparency and explainability.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
SEED_DIR = ROOT / "data" / "seed"


def load_grape_data() -> list[dict[str, Any]]:
    """Load grape variety data from seed files."""
    grapes = []
    
    # Load main grapes file (uses 'varieties' key)
    main_path = SEED_DIR / "grapes.json"
    if main_path.exists():
        data = json.loads(main_path.read_text(encoding="utf-8"))
        # Try both 'entities' and 'varieties' keys
        grape_list = data.get("entities", []) or data.get("varieties", [])
        grapes.extend(grape_list)
    
    # Load additional grape files
    for pattern in ["grapes-*.json"]:
        for path in SEED_DIR.glob(pattern):
            if path.name == "grapes.json":
                continue
            data = json.loads(path.read_text(encoding="utf-8"))
            # Try multiple possible keys
            grape_list = data.get("entities", []) or data.get("varieties", []) or data.get("grapes", [])
            grapes.extend(grape_list)
    
    return grapes


def load_appellation_data() -> list[dict[str, Any]]:
    """Load appellation/region data from seed files."""
    appellations = []
    
    for path in sorted(SEED_DIR.glob("appellations-*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        appellations.extend(data.get("entities", []))
    
    return appellations


def load_wine_database() -> list[dict[str, Any]]:
    """Load and normalize wine database from all seed sources."""
    wines = []
    
    # From grapes (primary source for varietal characteristics)
    for grape in load_grape_data():
        wine_entry = {
            "id": grape.get("id"),
            "name_zh": grape.get("name", {}).get("zh"),
            "name_en": grape.get("name", {}).get("en"),
            "type": "grape",
            "body": normalize_body(grape.get("body")),
            "tannin": normalize_tannin(grape.get("tannin")),
            "acidity": normalize_acidity(grape.get("acidity")),
            "sweetness": "dry",  # Most table wines are dry by default
            "typical_regions": extract_regions(grape),
            "food_pairings": extract_food_pairings(grape),
            "price_tier": estimate_price_tier(grape),
        }
        wines.append(wine_entry)
    
    # From appellations (region-based recommendations)
    for app in load_appellation_data():
        wine_entry = {
            "id": app.get("id"),
            "name_zh": app.get("name", {}).get("zh"),
            "name_en": app.get("name", {}).get("en"),
            "type": "appellation",
            "country": app.get("country"),
            "region_style": extract_region_style(app),
            "signature_grapes": extract_signature_grapes(app),
            "price_tier": estimate_appellation_price(app),
        }
        wines.append(wine_entry)
    
    return wines


def normalize_body(body: str | None) -> str:
    """Normalize body description to standard categories."""
    if not body:
        return "medium"
    
    body_lower = body.lower()
    if any(kw in body_lower for kw in ["light", "轻盈", "清淡"]):
        return "light"
    elif any(kw in body_lower for kw in ["full", "饱满", "厚重"]):
        return "full"
    else:
        return "medium"


def normalize_tannin(tannin: str | None) -> str:
    """Normalize tannin level."""
    if not tannin:
        return "medium"
    
    tannin_lower = tannin.lower()
    if any(kw in tannin_lower for kw in ["low", "低", "柔和"]):
        return "low"
    elif any(kw in tannin_lower for kw in ["high", "高", "强劲", "紧实"]):
        return "high"
    else:
        return "medium"


def normalize_acidity(acidity: str | None) -> str:
    """Normalize acidity level."""
    if not acidity:
        return "medium"
    
    acidity_lower = acidity.lower()
    if any(kw in acidity_lower for kw in ["low", "低", "圆润"]):
        return "low"
    elif any(kw in acidity_lower for kw in ["high", "高", "清爽", "脆爽"]):
        return "high"
    else:
        return "medium"


def extract_regions(grape: dict[str, Any]) -> list[str]:
    """Extract typical regions from grape data."""
    regions = []
    
    # Check various possible fields
    for field in ["regions", "typical_regions", "origin_regions"]:
        if field in grape:
            regions.extend(grape[field])
    
    return regions[:5]  # Limit to top 5


def extract_food_pairings(grape: dict[str, Any]) -> list[str]:
    """Extract food pairing suggestions."""
    pairings = []
    
    # Map tannin/acidity to typical pairings
    tannin = normalize_tannin(grape.get("tannin"))
    acidity = normalize_acidity(grape.get("acidity"))
    
    if tannin == "high":
        pairings.extend(["red_meat", "game", "aged_cheese"])
    elif tannin == "medium":
        pairings.extend(["poultry", "mushroom", "soft_cheese"])
    else:  # low tannin
        pairings.extend(["white_fish", "salmon", "vegetarian"])
    
    if acidity == "high":
        pairings.extend(["fried_food", "creamy_sauce", "shellfish"])
    
    return list(set(pairings))[:6]


def estimate_price_tier(grape: dict[str, Any]) -> str:
    """Estimate price tier based on grape prestige."""
    # This is a simplified heuristic - real implementation would use market data
    name_en = grape.get("name", {}).get("en", "").lower()
    
    premium_grapes = ["cabernet Sauvignon", "pinot noir", "sangiovese", "nebbiolo"]
    mid_tier_grapes = ["merlot", "syrah", "shiraz", "zinfandel"]
    
    if any(premium in name_en for premium in premium_grapes):
        return "mid_to_high"
    elif any(mid in name_en for mid in mid_tier_grapes):
        return "mid"
    else:
        return "entry_to_mid"


def extract_region_style(app: dict[str, Any]) -> str:
    """Extract region wine style description."""
    # Simplified - would be more sophisticated with actual data
    country = app.get("country", "")
    
    style_map = {
        "France": "classic_elegant",
        "Italy": "traditional_earthy",
        "USA": "fruit_forward",
        "Australia": "bold_fruity",
        "Chile": "value_friendly",
    }
    
    return style_map.get(country, "balanced")


def extract_signature_grapes(app: dict[str, Any]) -> list[str]:
    """Extract signature grapes for an appellation."""
    grapes = []
    
    if "grapes" in app:
        for grape in app["grapes"]:
            if isinstance(grape, dict):
                grapes.append(grape.get("name", {}).get("en", ""))
            else:
                grapes.append(str(grape))
    
    return grapes[:5]


def estimate_appellation_price(app: dict[str, Any]) -> str:
    """Estimate price tier for appellation wines."""
    # Heuristic based on region reputation
    country = app.get("country", "")
    
    premium_regions = ["Bordeaux", "Burgundy", "Napa Valley", "Barolo"]
    
    region_name = app.get("name", {}).get("en", "")
    if any(pr in region_name for pr in premium_regions):
        return "high"
    elif country in ["France", "Italy"]:
        return "mid_to_high"
    else:
        return "mid"


def calculate_composite_score(
    wine: dict[str, Any],
    preferences: dict[str, Any],
    weights: dict[str, float] | None = None
) -> float:
    """Calculate composite recommendation score for a wine."""
    if weights is None:
        weights = {
            "body_match": 0.25,
            "sweetness_match": 0.20,
            "price_fit": 0.20,
            "food_pairing": 0.25,
            "occasion_suitability": 0.10,
        }
    
    scores = {}
    
    # Body match
    if "body" in preferences:
        scores["body_match"] = calculate_body_score(wine.get("body"), preferences["body"])
    else:
        scores["body_match"] = 0.5
    
    # Sweetness match
    if "sweetness" in preferences:
        scores["sweetness_match"] = calculate_sweetness_score(wine.get("sweetness"), preferences["sweetness"])
    else:
        scores["sweetness_match"] = 0.5
    
    # Price fit
    if "price_range" in preferences:
        scores["price_fit"] = calculate_price_score(wine.get("price_tier"), preferences["price_range"])
    else:
        scores["price_fit"] = 0.5
    
    # Food pairing
    if "food_pairing" in preferences:
        scores["food_pairing"] = calculate_food_pairing_score(wine.get("food_pairings", []), preferences["food_pairing"])
    else:
        scores["food_pairing"] = 0.5
    
    # Occasion suitability (simplified)
    scores["occasion_suitability"] = 0.5
    
    # Weighted composite
    composite = sum(scores[dim] * weights[dim] for dim in weights)
    
    return round(composite, 3)


def calculate_body_score(wine_body: str | None, preferred_body: str) -> float:
    """Score body match (0-1)."""
    if not wine_body:
        return 0.5
    
    body_order = {"light": 0, "medium": 1, "full": 2}
    wine_val = body_order.get(wine_body, 1)
    pref_val = body_order.get(preferred_body, 1)
    
    diff = abs(wine_val - pref_val)
    return max(0.0, 1.0 - diff * 0.5)


def calculate_sweetness_score(wine_sweetness: str | None, preferred_sweetness: str) -> float:
    """Score sweetness match (0-1)."""
    if not wine_sweetness:
        return 0.5
    
    # Most wines are dry, so this is less discriminative
    if wine_sweetness == preferred_sweetness:
        return 1.0
    
    # Off-dry is middle ground
    if "off-dry" in [wine_sweetness, preferred_sweetness]:
        return 0.7
    
    return 0.3


def calculate_price_score(wine_price_tier: str | None, price_range: tuple[int, int]) -> float:
    """Score price fit (0-1)."""
    if not wine_price_tier:
        return 0.5
    
    # Map price tiers to approximate ranges (in CNY)
    tier_ranges = {
        "entry_to_mid": (50, 200),
        "mid": (150, 400),
        "mid_to_high": (300, 800),
        "high": (600, 5000),
    }
    
    wine_range = tier_ranges.get(wine_price_tier, (100, 500))
    
    # Check overlap with preferred range
    min_overlap = max(wine_range[0], price_range[0])
    max_overlap = min(wine_range[1], price_range[1])
    
    if max_overlap <= min_overlap:
        return 0.2  # Minimal overlap
    else:
        overlap_ratio = (max_overlap - min_overlap) / (price_range[1] - price_range[0])
        return min(1.0, overlap_ratio + 0.3)


def calculate_food_pairing_score(wine_pairings: list[str], preferred_food: str) -> float:
    """Score food pairing compatibility (0-1)."""
    if not wine_pairings or not preferred_food:
        return 0.5
    
    # Direct match
    if preferred_food in wine_pairings:
        return 1.0
    
    # Partial matches (e.g., "red_meat" matches "grilled_meat")
    food_categories = {
        "red_meat": ["beef", "lamb", "venison", "game"],
        "white_fish": ["seafood", "shellfish", "salmon"],
        "poultry": ["chicken", "duck", "turkey"],
        "vegetarian": ["vegetables", "mushroom", "cheese"],
    }
    
    preferred_categories = food_categories.get(preferred_food, [])
    for pairing in wine_pairings:
        if pairing in preferred_categories or any(cat in pairing for cat in preferred_categories):
            return 0.8
    
    return 0.3


def generate_recommendation_reasons(
    wine: dict[str, Any],
    preferences: dict[str, Any]
) -> list[str]:
    """Generate human-readable reasons for recommendation."""
    reasons = []
    
    # Body reason
    if "body" in preferences and wine.get("body") == preferences["body"]:
        body_zh = {"light": "轻盈", "medium": "中等", "full": "饱满"}
        reasons.append(f"酒体{body_zh.get(wine['body'], wine['body'])}，符合您的偏好")
    
    # Food pairing reason
    if "food_pairing" in preferences:
        pairings = wine.get("food_pairings", [])
        if preferences["food_pairing"] in pairings:
            food_zh = {
                "red_meat": "红肉",
                "white_fish": "白肉/海鲜",
                "poultry": "禽类",
                "vegetarian": "素食",
            }
            reasons.append(f"适合搭配{food_zh.get(preferences['food_pairing'], preferences['food_pairing'])}")
    
    # Price reason
    if "price_range" in preferences:
        reasons.append("价格在您的预算范围内")
    
    # Default reason if none generated
    if not reasons:
        reasons.append("基于您的口味偏好的综合推荐")
    
    return reasons[:3]  # Limit to top 3 reasons


def recommend_wines(
    preferences: dict[str, Any],
    wine_database: list[dict[str, Any]] | None = None,
    top_n: int = 5,
    weights: dict[str, float] | None = None
) -> list[dict[str, Any]]:
    """Main recommendation function.
    
    Args:
        preferences: User preferences dict with keys like 'body', 'sweetness', 
                     'price_range', 'food_pairing', 'occasion'
        wine_database: Optional pre-loaded wine database (loads from seed if None)
        top_n: Number of recommendations to return
        weights: Optional custom scoring weights
    
    Returns:
        List of recommended wines with scores and reasons, sorted by score descending
    """
    if wine_database is None:
        wine_database = load_wine_database()
    
    scored_wines = []
    
    for wine in wine_database:
        score = calculate_composite_score(wine, preferences, weights)
        reasons = generate_recommendation_reasons(wine, preferences)
        
        scored_wines.append({
            "wine": wine,
            "score": score,
            "reasons": reasons,
        })
    
    # Sort by score descending
    scored_wines.sort(key=lambda x: x["score"], reverse=True)
    
    return scored_wines[:top_n]


if __name__ == "__main__":
    # CLI interface for testing
    import argparse
    
    parser = argparse.ArgumentParser(description="AI Sommelier recommendation engine")
    parser.add_argument("--body", choices=["light", "medium", "full"], help="Preferred body")
    parser.add_argument("--sweetness", choices=["dry", "off-dry", "sweet"], default="dry", help="Preferred sweetness")
    parser.add_argument("--food", help="Food pairing (red_meat, white_fish, poultry, vegetarian)")
    parser.add_argument("--price-min", type=int, default=100, help="Minimum price (CNY)")
    parser.add_argument("--price-max", type=int, default=500, help="Maximum price (CNY)")
    parser.add_argument("--top", type=int, default=5, help="Number of recommendations")
    
    args = parser.parse_args()
    
    preferences = {
        "body": args.body,
        "sweetness": args.sweetness,
        "food_pairing": args.food,
        "price_range": (args.price_min, args.price_max),
    }
    
    print("Loading wine database...")
    wines = load_wine_database()
    print(f"Loaded {len(wines)} wines\n")
    
    print("Generating recommendations...\n")
    recommendations = recommend_wines(preferences, wines, top_n=args.top)
    
    for i, rec in enumerate(recommendations, 1):
        wine = rec["wine"]
        print(f"{i}. {wine.get('name_zh') or wine.get('name_en')} ({wine.get('id')})")
        print(f"   Score: {rec['score']}")
        print(f"   Type: {wine.get('type')}")
        if wine.get("body"):
            print(f"   Body: {wine['body']}, Tannin: {wine.get('tannin')}, Acidity: {wine.get('acidity')}")
        print(f"   Reasons: {'; '.join(rec['reasons'])}")
        print()
