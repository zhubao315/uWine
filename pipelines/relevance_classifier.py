#!/usr/bin/env python3
"""Content Relevance Classifier (Round 6)."""

import re
from typing import Tuple


CATEGORIES = {
    'policy_regulation': ['法规', '政策', 'regulation', 'law', 'EU wine law'],
    'market_trade': ['市场', '贸易', 'export', 'import', 'price', 'supply'],
    'region_appellation': ['产区', 'AOC', 'DOC', 'AVA', 'Bordeaux', 'Napa'],
    'winery_producer': ['酒庄', 'producer', 'winery', 'family-owned'],
    'grape_variety': ['品种', 'grape', 'variety', 'Chardonnay', 'Pinot Noir'],
    'vintage_climate': ['年份', 'vintage', 'climate', 'harvest', 'weather'],
    'winemaking_tech': ['酿造', 'winemaking', 'fermentation', 'aging'],
    'education_tasting': ['品鉴', 'tasting', 'education', 'course', 'WSET'],
    'wine_tourism': ['旅游', 'tourism', 'hospitality', 'hotel', 'travel'],
    'spirits_other': ['烈酒', 'spirits', 'whisky', 'vodka'],
}


def classify_item(text: str) -> Tuple[str, float]:
    """Classify text into category with confidence score."""
    text_lower = text.lower()
    
    category_scores = {}
    for category, keywords in CATEGORIES.items():
        score = sum(1 for kw in keywords if kw.lower() in text_lower)
        if score > 0:
            category_scores[category] = score / len(keywords)
    
    if not category_scores:
        return ('uncategorized', 0.0)
    
    best_category = max(category_scores, key=category_scores.get)
    confidence = min(category_scores[best_category] * 2, 1.0)  # Scale up
    
    return (best_category, confidence)


def should_feature_on_homepage(item: dict) -> bool:
    """Check if item should be featured on homepage."""
    text = f"{item.get('title', '')} {item.get('summary_excerpt', '')}"
    category, score = classify_item(text)
    
    # Filter out tourism and spirits
    if category in ['wine_tourism', 'spirits_other']:
        return False
    
    # Require minimum relevance
    if score < 0.7:
        return False
    
    return True


if __name__ == "__main__":
    # Simple test
    test_texts = [
        "New EU wine regulation announced today",
        "Bordeaux harvest starts early due to warm autumn",
        "Wine tourism booms in Tuscany",
        "Chardonnay grape variety profile guide",
    ]
    
    print("Testing relevance classifier:")
    print("=" * 60)
    
    for text in test_texts:
        cat, conf = classify_item(text)
        print(f"\nText: {text[:50]}...")
        print(f"Category: {cat}")
        print(f"Confidence: {conf:.2f}")
        print(f"Feature on homepage: {should_feature_on_homepage({'title': text, 'summary_excerpt': ''})}")