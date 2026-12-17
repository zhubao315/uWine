"""Intelligence trend analysis and topic tracking.

Analyzes collected intelligence over time to identify:
- Emerging topics and regions
- Source diversity and concentration
- Entity frequency trends
- Content quality patterns

Outputs trend reports for editorial planning and coverage gap identification.
"""
from __future__ import annotations

import json
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
INTEL_DIR = ROOT / "data" / "intelligence"


def load_recent_items(days: int = 7) -> list[dict[str, Any]]:
    """Load items from recent daily archives."""
    items = []
    today = datetime.now(timezone.utc).date()
    
    for i in range(days):
        date = today - timedelta(days=i)
        path = INTEL_DIR / "daily" / f"{date.isoformat()}.json"
        if path.exists():
            data = json.loads(path.read_text(encoding="utf-8"))
            items.extend(data.get("items", []))
    
    return items


def analyze_entity_trends(items: list[dict[str, Any]]) -> dict[str, Any]:
    """Track entity frequency and identify emerging topics."""
    entity_counts: Counter = Counter()
    entity_by_date: dict[str, Counter] = defaultdict(Counter)
    
    for item in items:
        pub_date = item.get("published_at", "")[:10]  # YYYY-MM-DD
        for ent in item.get("entities", []):
            ent_name = ent.get("name_zh") or ent.get("name_en", "")
            if ent_name:
                entity_counts[ent_name] += 1
                entity_by_date[pub_date][ent_name] += 1
    
    # Identify emerging entities (recent spike)
    recent_dates = sorted(entity_by_date.keys(), reverse=True)[:3]
    older_dates = sorted(entity_by_date.keys(), reverse=True)[3:7]
    
    emerging = []
    for ent, count in entity_counts.most_common(20):
        recent_count = sum(entity_by_date[d].get(ent, 0) for d in recent_dates)
        older_count = sum(entity_by_date[d].get(ent, 0) for d in older_dates)
        
        if recent_count > older_count * 1.5 and recent_count >= 3:
            emerging.append({
                "entity": ent,
                "recent_count": recent_count,
                "older_count": older_count,
                "trend": "emerging"
            })
    
    return {
        "top_entities": [
            {"entity": ent, "count": count}
            for ent, count in entity_counts.most_common(15)
        ],
        "emerging_topics": emerging[:10],
        "total_unique_entities": len(entity_counts),
    }


def analyze_source_diversity(items: list[dict[str, Any]]) -> dict[str, Any]:
    """Analyze source distribution and concentration."""
    source_counts: Counter = Counter()
    publisher_counts: Counter = Counter()
    
    for item in items:
        source_counts[item.get("source_id", "unknown")] += 1
        publisher_counts[item.get("publisher", "Unknown")] += 1
    
    total = len(items)
    if total == 0:
        return {"diversity_score": 0}
    
    # Calculate Shannon diversity index
    import math
    diversity = 0
    for count in source_counts.values():
        p = count / total
        if p > 0:
            diversity -= p * math.log(p)
    
    # Normalize to 0-1 (max diversity = log(number of sources))
    max_diversity = math.log(len(source_counts)) if len(source_counts) > 1 else 1
    normalized_diversity = diversity / max_diversity if max_diversity > 0 else 0
    
    return {
        "source_distribution": [
            {"source_id": src, "count": count, "percentage": round(count/total*100, 1)}
            for src, count in source_counts.most_common()
        ],
        "publisher_distribution": [
            {"publisher": pub, "count": count}
            for pub, count in publisher_counts.most_common(10)
        ],
        "diversity_score": round(normalized_diversity, 2),
        "unique_sources": len(source_counts),
        "unique_publishers": len(publisher_counts),
    }


def analyze_quality_patterns(items: list[dict[str, Any]]) -> dict[str, Any]:
    """Analyze quality metrics across collection."""
    grades: Counter = Counter()
    confidence_scores = []
    entity_coverage = []
    
    for item in items:
        # Grade distribution
        grade = item.get("grading", {}).get("grade")
        if grade:
            grades[grade] += 1
        
        # Confidence scores
        confidence = item.get("verification", {}).get("confidence")
        if confidence is not None:
            confidence_scores.append(confidence)
        
        # Entity coverage
        entities = item.get("entities", [])
        entity_coverage.append(len(entities))
    
    avg_confidence = sum(confidence_scores) / len(confidence_scores) if confidence_scores else 0
    avg_entities = sum(entity_coverage) / len(entity_coverage) if entity_coverage else 0
    
    return {
        "grade_distribution": dict(grades),
        "average_confidence": round(avg_confidence, 1),
        "average_entities_per_item": round(avg_entities, 1),
        "items_with_entities": sum(1 for e in entity_coverage if e > 0),
        "items_without_entities": sum(1 for e in entity_coverage if e == 0),
    }


def identify_coverage_gaps(items: list[dict[str, Any]]) -> dict[str, Any]:
    """Identify potential coverage gaps."""
    # Check for underrepresented regions/countries
    region_counts: Counter = Counter()
    country_counts: Counter = Counter()
    
    for item in items:
        for ent in item.get("entities", []):
            ent_id = ent.get("id", "")
            if ent_id.startswith("region-"):
                region_counts[ent.get("name_zh") or ent.get("name_en", "")] += 1
            elif ent_id.startswith("country-"):
                country_counts[ent.get("name_zh") or ent.get("name_en", "")] += 1
    
    # Major wine regions that should be covered
    major_regions = [
        "波尔多", "勃艮第", "香槟", "罗讷河谷", "卢瓦尔河谷",  # France
        "托斯卡纳", "皮埃蒙特", "威尼托",  # Italy
        "里奥哈", "纳帕谷", "索诺玛",  # Spain, USA
        "巴罗萨谷", "玛格丽特河",  # Australia
        "中央山谷",  # Chile
        "门多萨",  # Argentina
        "贺兰山东麓",  # China
    ]
    
    missing_regions = [r for r in major_regions if region_counts.get(r, 0) == 0]
    undercovered = [r for r in major_regions if 0 < region_counts.get(r, 0) <= 2]
    
    return {
        "missing_major_regions": missing_regions,
        "undercovered_regions": undercovered[:10],
        "region_coverage": dict(region_counts.most_common(20)),
        "country_coverage": dict(country_counts.most_common(15)),
    }


def generate_trend_report(items: list[dict[str, Any]], days: int = 7) -> dict[str, Any]:
    """Generate comprehensive trend analysis report."""
    if not items:
        return {"date": None, "error": "No items to analyze"}
    
    entity_trends = analyze_entity_trends(items)
    source_diversity = analyze_source_diversity(items)
    quality_patterns = analyze_quality_patterns(items)
    coverage_gaps = identify_coverage_gaps(items)
    
    return {
        "analysis_date": datetime.now(timezone.utc).date().isoformat(),
        "period_days": days,
        "total_items_analyzed": len(items),
        "entity_trends": entity_trends,
        "source_diversity": source_diversity,
        "quality_patterns": quality_patterns,
        "coverage_gaps": coverage_gaps,
        "recommendations": generate_recommendations(entity_trends, source_diversity, coverage_gaps),
    }


def generate_recommendations(
    entity_trends: dict[str, Any],
    source_diversity: dict[str, Any],
    coverage_gaps: dict[str, Any]
) -> list[str]:
    """Generate actionable recommendations based on analysis."""
    recommendations = []
    
    # Coverage gap recommendations
    missing = coverage_gaps.get("missing_major_regions", [])
    if missing:
        recommendations.append(f"Consider adding sources covering: {', '.join(missing[:5])}")
    
    # Source diversity recommendations
    diversity_score = source_diversity.get("diversity_score", 0)
    if diversity_score < 0.5:
        recommendations.append("Source diversity is low — consider adding more RSS feeds")
    
    unique_sources = source_diversity.get("unique_sources", 0)
    if unique_sources < 4:
        recommendations.append(f"Only {unique_sources} active sources — aim for 6+ for better coverage")
    
    # Entity trend recommendations
    emerging = entity_trends.get("emerging_topics", [])
    if emerging:
        top_emerging = [e["entity"] for e in emerging[:3]]
        recommendations.append(f"Emerging topics to monitor: {', '.join(top_emerging)}")
    
    # Quality recommendations
    quality = entity_trends.get("total_unique_entities", 0)
    if quality < 10:
        recommendations.append("Low entity diversity — review relevance filters")
    
    return recommendations


if __name__ == "__main__":
    # CLI interface
    import argparse
    
    parser = argparse.ArgumentParser(description="Analyze intelligence trends")
    parser.add_argument("--days", type=int, default=7, help="Number of days to analyze")
    parser.add_argument("--output", default=None, help="Output JSON file")
    
    args = parser.parse_args()
    
    items = load_recent_items(args.days)
    report = generate_trend_report(items, args.days)
    
    output = json.dumps(report, ensure_ascii=False, indent=2)
    
    if args.output:
        output_path = ROOT / args.output
        output_path.write_text(output + "\n", encoding="utf-8")
        print(f"Wrote {output_path.relative_to(ROOT)}")
    else:
        print(output)
