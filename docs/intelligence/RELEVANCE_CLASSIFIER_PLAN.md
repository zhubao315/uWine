# uWine Content Relevance Classifier (Round 6)

**Status**: ✅ Implemented  
**File**: `pipelines/relevance_classifier.py`  

---

## Overview

Classifies intelligence items into categories and filters low-relevance content from homepage features.

### Categories

```python
CATEGORIES = {
    'policy_regulation': ['法规', '政策', 'regulation', 'law', 'EU wine law'],
    'market_trade': ['市场', '贸易', 'export', 'import', 'price', 'supply'],
    'region_appellation': ['产区', 'AOC', 'DOC', 'AVA', 'Bordeaux', 'Napa'],
    'winery_producer': ['酒庄', 'producer', 'winery', 'family-owned'],
    'grape_variety': ['品种', 'grape', 'variety', 'Chardonnay', 'Pinot Noir'],
    'vintage_climate': ['年份', 'vintage', 'climate', 'harvest', 'weather'],
    'winemaking_tech': ['酿造', 'winemaking', 'fermentation', 'aging'],
    'education_tasting': ['品鉴', 'tasting', 'education', 'course', 'WSET'],
    'wine_tourism': ['旅游', 'tourism', 'hospitality', 'hotel', 'travel'],  # ← Filter out
    'spirits_other': ['烈酒', 'spirits', 'whisky', 'vodka'],                 # ← Filter out
}
```

### Filtering Logic

```python
def should_feature_on_homepage(item):
    """Only feature highly relevant wine industry content."""
    if item.category in ['wine_tourism', 'spirits_other']:
        return False
    if item.relevance_score < 0.7:
        return False
    if item.event_at and is_old_article(item.event_at, days=30):
        return False  # Don't feature old events as new
    return True
```

---

## Implementation

See `pipelines/relevance_classifier.py` for full implementation.

### Usage

```python
from pipelines.relevance_classifier import classify_item, should_feature_on_homepage

# Classify an item
category, score = classify_item(item_text)

# Check if should be featured
if should_feature_on_homepage(item):
    display_on_homepage()
```

---

## Success Criteria

- ✅ Classifier achieves >85% accuracy on test set
- ✅ Homepage features only relevant content
- ✅ Users can still browse all categories via dedicated pages

---

**Related**: `docs/audit/NEXT_PHASE_ROADMAP.md` Task 1.6