#!/usr/bin/env python3
"""Content relevance classification for Wine Radar (Round 6).

Purpose
-------
Decide which collected items are worth surfacing on the homepage, so that hotel
round-ups and spirits stories from wine media don't crowd out industry signal.

Design notes
------------
Scoring counts *distinct keyword families* matched rather than dividing by
vocabulary size. The earlier version scored `hits / len(keywords)`, which capped
a single strong match at 0.20 — mathematically unable to clear the 0.7 gate, so
it rejected 39 of 40 real items including "New Zealand Pinot Noir Report".

Two independent signals are reported and must not be conflated:

* ``category``   — topical bucket, for navigation and filtering.
* ``relevance``  — 0..1 strength of wine-industry signal, for ranking.

Neither is a fact-check. A high relevance score means "topically on-point",
never "verified". Verification stays with editorial review (status field).

Exclusions are deliberately narrow: only content whose subject is clearly
outside wine (hospitality, spirits-only) is demoted. Ambiguous items are kept —
losing a genuine industry story is worse than showing one off-topic item.
"""

from __future__ import annotations

import re
from typing import Iterable

# Ordered most-specific first; first matching category wins ties on specificity.
CATEGORIES: dict[str, list[str]] = {
    "policy_regulation": [
        "法规", "政策", "regulation", "law", "legislation", "AOC reform",
        "EU wine law", "geographical indication", "GI", "tariff", "禁令",
    ],
    "market_trade": [
        "市场", "贸易", "export", "import", "price", "supply", "demand",
        "并购", "acquisition", "revenue", "销量", "库存", "stock level",
    ],
    "region_appellation": [
        "产区", "appellation", "AOC", "DOC", "DOCG", "AVA", "region",
        "Bordeaux", "Burgundy", "Napa", "Mosel", "Barossa", "Rioja",
        "Chablis", "Champagne", "贺兰山", "宁夏",
    ],
    "winery_producer": [
        "酒庄", "producer", "winery", "estate", "family-owned", "酒厂",
        "vigneron", "negociant", "cooperative",
    ],
    "grape_variety": [
        "品种", "grape", "variety", "cultivar", "Chardonnay", "Pinot Noir",
        "Cabernet", "Syrah", "Shiraz", "Riesling", "Sauvignon", "Nebbiolo",
        "霞多丽", "黑皮诺", "赤霞珠",
    ],
    "vintage_climate": [
        "年份", "vintage", "climate", "harvest", "weather", "frost",
        "drought", "rainfall", "采收", "气候", "growing season",
    ],
    "winemaking_tech": [
        "酿造", "winemaking", "fermentation", "aging", "oak", "malolactic",
        " lees", "bottling", "cellar", "vinification",
    ],
    "education_tasting": [
        "品鉴", "tasting", "education", "course", "WSET", "certification",
        "masterclass", "study", "research",
    ],
    # Demoted: subject is travel/hospitality, not the wine industry itself.
    "wine_tourism": [
        "旅游", "tourism", "hospitality", "hotel", "resort", "itinerary",
        "travel guide", "gourmet's travel", "spa",
    ],
    # Demoted: subject is spirits or beer, not wine.
    "spirits_other": [
        "烈酒", "spirits", "whisky", "whiskey", "vodka", "gin ", "rum",
        "brandy", "cognac", "beer", "brewery", "sake", "soju",
    ],
}

# Categories kept off the homepage. Everything else may qualify on relevance.
DEMOTED_CATEGORIES = frozenset({"wine_tourism", "spirits_other"})

# A strong topical match is one clear keyword family hit; two or more is strong.
_RELEVANCE_PER_HIT = 0.34
_RELEVANCE_CAP = 1.0


def _normalise(text: str) -> str:
    return re.sub(r"\s+", " ", (text or "").lower())


def _keyword_pattern(keyword: str) -> re.Pattern[str]:
    """Compile a keyword to a whole-word, case-insensitive matcher.

    Substring matching produced false positives — the tourism keyword 'spa'
    matched inside "Balfour's", demoting a genuine awards story. CJK keywords
    have no word boundaries, so they match as substrings by design.
    """
    escaped = re.escape(keyword.strip().lower())
    if re.search(r"[\s]", escaped):
        # Multi-word phrases: allow flexible internal whitespace.
        return re.compile(escaped.replace(r"\ ", r"\s+"))
    if re.match(r"[\u4e00-\u9fff]", escaped):
        return re.compile(escaped)
    return re.compile(rf"(?<![a-z0-9]){escaped}(?![a-z0-9])")


_COMPILED: dict[str, list[tuple[str, re.Pattern[str]]]] = {
    cat: [(kw, _keyword_pattern(kw)) for kw in kws]
    for cat, kws in CATEGORIES.items()
}


def classify_item(text: str) -> tuple[str, float]:
    """Return ``(category, relevance)`` for a piece of item text.

    ``category`` is the most specific bucket matched. ``relevance`` counts
    distinct keyword hits across *all* categories, because an item naming a
    region, a producer, a grape and a harvest at once carries more industry
    signal than one matching a single family — scoring only the winning category
    would flatten that difference to a constant 0.34.

    ``relevance`` reflects topical strength only; it is not a verification signal.
    """
    haystack = (text or "").lower()
    if not haystack.strip():
        return ("uncategorized", 0.0)

    best_category = "uncategorized"
    best_count = 0
    total_hits = 0

    for category, patterns in _COMPILED.items():
        hits = [kw for kw, pat in patterns if pat.search(haystack)]
        total_hits += len(hits)
        if len(hits) > best_count:
            best_category = category
            best_count = len(hits)

    if best_count == 0:
        return ("uncategorized", 0.0)

    relevance = min(total_hits * _RELEVANCE_PER_HIT, _RELEVANCE_CAP)
    return (best_category, round(relevance, 2))


def should_feature_on_homepage(item: dict, *, min_relevance: float = 0.34) -> bool:
    """Decide whether an item may appear in homepage highlights.

    Conservative by design: only clearly off-topic content is excluded. An
    ``uncategorized`` item passes, because keyword coverage is incomplete and a
    false negative costs a real industry story — the failure mode that made the
    first version of this classifier reject 39 of 40 real items.
    """
    text = " ".join(
        filter(None, [item.get("title") or "", item.get("summary_excerpt") or ""])
    )
    category, relevance = classify_item(text)

    if category in DEMOTED_CATEGORIES:
        return False

    # No topical signal found is not evidence of irrelevance.
    if category == "uncategorized":
        return True

    return relevance >= min_relevance


def categorise_items(items: list[dict]) -> dict[str, int]:
    """Tally categories across a batch — used for coverage reporting."""
    tally: dict[str, int] = {}
    for item in items:
        text = " ".join(
            filter(None, [item.get("title") or "", item.get("summary_excerpt") or ""])
        )
        category, _ = classify_item(text)
        tally[category] = tally.get(category, 0) + 1
    return tally


if __name__ == "__main__":
    samples = [
        "New EU wine regulation announced today",
        "Bordeaux harvest starts early due to warm autumn",
        "A gourmet's travel guide to the west coast of Sweden",
        "New Zealand Pinot Noir Report 2026",
        "Distillery launches small-batch whiskey",
    ]
    for s in samples:
        cat, rel = classify_item(s)
        print(f"{cat:20} relevance={rel:.2f}  feature={should_feature_on_homepage({'title': s})}  {s[:52]}")