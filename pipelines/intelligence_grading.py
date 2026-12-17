"""Intelligence item grading and recommendation system.

Grades collected intelligence items on multiple dimensions:
- Source credibility (curated vs discovery feeds)
- Entity relevance (regions, grapes, countries mentioned)
- Content depth (title length, summary richness)
- Recency (freshness of publication date)
- Topic diversity (unique entities, topic coverage)

Outputs a grade (A/B/C/D) and recommendation score (0-100) for each item.
Items are sorted by recommendation score for daily digest prioritization.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
INTEL_DIR = ROOT / "data" / "intelligence"

# Source credibility tiers (higher = more credible)
SOURCE_CREDIBILITY = {
    "src-decanter": 95,          # Curated wine magazine
    "src-jancis-robinson": 98,   # Master of Wine authority
    "src-winefolly": 90,         # Wine education platform
    "src-oiv": 100,              # International Organisation of Vine and Wine
    "src-google-news-ningxia": 70,    # Discovery feed (query-based)
    "src-google-news-china-wine": 65, # Discovery feed (query-based)
}

# Entity weight by type (higher = more relevant for wine intelligence)
ENTITY_WEIGHTS = {
    "region": 10,
    "country": 8,
    "grape": 6,
    "winery": 7,
    "appellation": 9,
}


def calculate_source_score(source_id: str) -> int:
    """Score based on source credibility."""
    return SOURCE_CREDIBILITY.get(source_id, 50)


def calculate_entity_score(entities: list[dict[str, Any]]) -> int:
    """Score based on entity relevance and diversity."""
    if not entities:
        return 0
    
    # Count unique entity types and total weight
    type_counts: dict[str, int] = {}
    total_weight = 0
    
    for ent in entities:
        ent_id = ent.get("id", "")
        # Infer type from ID prefix
        if ent_id.startswith("region-"):
            etype = "region"
        elif ent_id.startswith("country-"):
            etype = "country"
        elif ent_id.startswith("grape-"):
            etype = "grape"
        elif ent_id.startswith("winery-"):
            etype = "winery"
        else:
            etype = "other"
        
        type_counts[etype] = type_counts.get(etype, 0) + 1
        total_weight += ENTITY_WEIGHTS.get(etype, 3)
    
    # Bonus for diversity (multiple entity types)
    diversity_bonus = len(type_counts) * 5
    
    return min(100, total_weight + diversity_bonus)


def calculate_content_score(item: dict[str, Any]) -> int:
    """Score based on content richness."""
    score = 0
    
    # Title length (longer titles often indicate more specific content)
    title = item.get("title", "")
    if len(title) > 60:
        score += 15
    elif len(title) > 40:
        score += 10
    elif len(title) > 20:
        score += 5
    
    # Summary excerpt length
    summary = item.get("summary_excerpt", "")
    if len(summary) > 200:
        score += 20
    elif len(summary) > 100:
        score += 15
    elif len(summary) > 50:
        score += 10
    
    # Chinese translation quality (has all three fields)
    if item.get("title_zh") and item.get("excerpt_zh") and item.get("summary_zh"):
        score += 10
    
    return min(100, score)


def calculate_recency_score(published_at: str) -> int:
    """Score based on publication recency."""
    try:
        pub_dt = datetime.fromisoformat(published_at.replace("Z", "+00:00"))
        now = datetime.now(timezone.utc)
        age_hours = (now - pub_dt).total_seconds() / 3600
        
        if age_hours < 12:
            return 100
        elif age_hours < 24:
            return 90
        elif age_hours < 48:
            return 75
        elif age_hours < 72:
            return 60
        elif age_hours < 168:  # 1 week
            return 40
        else:
            return 20
    except Exception:
        return 30  # Default if parsing fails


def grade_item(item: dict[str, Any]) -> dict[str, Any]:
    """Calculate grade and recommendation score for an item."""
    source_score = calculate_source_score(item.get("source_id", ""))
    entity_score = calculate_entity_score(item.get("entities", []))
    content_score = calculate_content_score(item)
    recency_score = calculate_recency_score(item.get("published_at", ""))
    
    # Weighted combination (source credibility matters most)
    recommendation_score = int(
        source_score * 0.35 +
        entity_score * 0.25 +
        content_score * 0.20 +
        recency_score * 0.20
    )
    
    # Grade assignment
    if recommendation_score >= 85:
        grade = "A"
    elif recommendation_score >= 70:
        grade = "B"
    elif recommendation_score >= 55:
        grade = "C"
    else:
        grade = "D"
    
    return {
        "grade": grade,
        "recommendation_score": recommendation_score,
        "breakdown": {
            "source": source_score,
            "entity": entity_score,
            "content": content_score,
            "recency": recency_score,
        }
    }


def grade_all_items(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Grade all items and add grading metadata."""
    graded = []
    for item in items:
        grading = grade_item(item)
        item_with_grade = {**item, "grading": grading}
        graded.append(item_with_grade)
    
    # Sort by recommendation score (highest first)
    graded.sort(key=lambda x: x["grading"]["recommendation_score"], reverse=True)
    
    return graded


def generate_daily_digest(graded_items: list[dict[str, Any]], top_n: int = 10) -> dict[str, Any]:
    """Generate a prioritized daily digest with recommendations."""
    if not graded_items:
        return {"date": None, "recommended": [], "stats": {}}
    
    # Top recommendations
    recommended = graded_items[:top_n]
    
    # Statistics
    grade_counts: dict[str, int] = {}
    for item in graded_items:
        grade = item["grading"]["grade"]
        grade_counts[grade] = grade_counts.get(grade, 0) + 1
    
    # Entity coverage
    all_entities: set[str] = set()
    for item in graded_items:
        for ent in item.get("entities", []):
            all_entities.add(ent.get("name_zh") or ent.get("name_en", ""))
    
    return {
        "date": datetime.now(timezone.utc).date().isoformat(),
        "recommended": [
            {
                "item_id": item["item_id"],
                "title": item["title"],
                "title_zh": item.get("title_zh"),
                "publisher": item.get("publisher"),
                "grade": item["grading"]["grade"],
                "score": item["grading"]["recommendation_score"],
                "url": item.get("url"),
            }
            for item in recommended
        ],
        "stats": {
            "total_items": len(graded_items),
            "grade_distribution": grade_counts,
            "unique_entities": len(all_entities),
            "top_sources": list(set(item.get("publisher", "") for item in graded_items))[:5],
        }
    }


if __name__ == "__main__":
    # CLI interface for testing
    import argparse
    
    parser = argparse.ArgumentParser(description="Grade intelligence items")
    parser.add_argument("--input", default="data/intelligence/latest.json", help="Input JSON file")
    parser.add_argument("--output", default=None, help="Output graded JSON file (default: print to stdout)")
    parser.add_argument("--digest", action="store_true", help="Generate daily digest instead of grading all")
    
    args = parser.parse_args()
    
    input_path = ROOT / args.input
    if not input_path.exists():
        print(f"Error: {input_path} not found")
        exit(1)
    
    data = json.loads(input_path.read_text(encoding="utf-8"))
    items = data.get("items", [])
    
    if args.digest:
        digest = generate_daily_digest(grade_all_items(items))
        print(json.dumps(digest, ensure_ascii=False, indent=2))
    else:
        graded = grade_all_items(items)
        output = json.dumps(graded, ensure_ascii=False, indent=2)
        
        if args.output:
            output_path = ROOT / args.output
            output_path.write_text(output + "\n", encoding="utf-8")
            print(f"Wrote {output_path.relative_to(ROOT)} ({len(graded)} items graded)")
        else:
            print(output)
