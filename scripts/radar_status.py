#!/usr/bin/env python3
"""Quick status check for Wine Radar intelligence system.

Shows:
- Last collection date and item count
- Source health status
- Quality metrics (verification, grading)
- Recent trends and coverage gaps
- Any flagged items needing review

Usage:
    python3 scripts/radar_status.py
"""
from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INTEL_DIR = ROOT / "data" / "intelligence"


def load_json(path: Path) -> dict | None:
    """Load JSON file if it exists."""
    if not path.exists():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception as e:
        print(f"⚠️  Error loading {path.name}: {e}")
        return None


def check_latest_collection() -> dict:
    """Check latest collection status."""
    latest = load_json(INTEL_DIR / "latest.json")
    if not latest:
        return {"status": "no_data", "message": "No collection data found"}
    
    items = latest.get("items", [])
    generated_at = latest.get("generated_at", "unknown")
    
    # Check source health
    sources = latest.get("sources", [])
    failed_sources = [s for s in sources if not s.get("ok")]
    
    return {
        "status": "ok",
        "generated_at": generated_at,
        "total_items": len(items),
        "active_sources": len([s for s in sources if s.get("ok")]),
        "failed_sources": len(failed_sources),
        "failed_source_ids": [s["source_id"] for s in failed_sources],
    }


def check_quality_metrics() -> dict:
    """Check verification and grading metrics."""
    verification = load_json(INTEL_DIR / "verification-report.json")
    digest = load_json(INTEL_DIR / "daily-digest.json")
    
    result = {}
    
    if verification:
        stats = verification.get("stats", {})
        result["verification"] = {
            "total_verified": stats.get("total_verified", 0),
            "average_confidence": stats.get("average_confidence", 0),
            "flagged_count": stats.get("flagged_count", 0),
            "status_distribution": stats.get("status_distribution", {}),
        }
    
    if digest:
        digest_stats = digest.get("stats", {})
        result["grading"] = {
            "total_graded": digest_stats.get("total_items", 0),
            "grade_distribution": digest_stats.get("grade_distribution", {}),
            "unique_entities": digest_stats.get("unique_entities", 0),
        }
    
    return result


def check_trends() -> dict:
    """Check recent trends and coverage gaps."""
    trend = load_json(INTEL_DIR / "trend-report.json")
    if not trend:
        return {"status": "no_data"}
    
    entity_trends = trend.get("entity_trends", {})
    coverage_gaps = trend.get("coverage_gaps", {})
    recommendations = trend.get("recommendations", [])
    
    return {
        "analysis_period_days": trend.get("period_days"),
        "total_items_analyzed": trend.get("total_items_analyzed"),
        "top_entities": entity_trends.get("top_entities", [])[:5],
        "emerging_topics": entity_trends.get("emerging_topics", []),
        "missing_regions": coverage_gaps.get("missing_major_regions", []),
        "recommendations": recommendations,
    }


def check_flagged_items() -> list:
    """Check for items needing review."""
    verification = load_json(INTEL_DIR / "verification-report.json")
    if not verification:
        return []
    
    return verification.get("flagged_items", [])


def main():
    """Print status report."""
    print("=" * 70)
    print("WINE RADAR INTELLIGENCE SYSTEM STATUS")
    print("=" * 70)
    print()
    
    # Collection status
    collection = check_latest_collection()
    print("📥 COLLECTION STATUS")
    print("-" * 70)
    if collection["status"] == "ok":
        print(f"Last updated: {collection['generated_at']}")
        print(f"Total items: {collection['total_items']}")
        print(f"Active sources: {collection['active_sources']}/6")
        if collection['failed_sources'] > 0:
            print(f"⚠️  Failed sources: {', '.join(collection['failed_source_ids'])}")
        else:
            print("✅ All sources operational")
    else:
        print(f"❌ {collection['message']}")
    print()
    
    # Quality metrics
    quality = check_quality_metrics()
    if quality:
        print("🔍 QUALITY METRICS")
        print("-" * 70)
        
        if "verification" in quality:
            v = quality["verification"]
            print(f"Verified items: {v['total_verified']}")
            print(f"Average confidence: {v['average_confidence']}")
            print(f"Flagged for review: {v['flagged_count']}")
            
            status_dist = v.get("status_distribution", {})
            if status_dist:
                print("Status distribution:")
                for status, count in sorted(status_dist.items()):
                    emoji = "✅" if status == "verified" else "⚠️" if status == "needs_review" else "🚩"
                    print(f"  {emoji} {status}: {count}")
        
        if "grading" in quality:
            g = quality["grading"]
            print(f"\nGraded items: {g['total_graded']}")
            print(f"Unique entities: {g['unique_entities']}")
            
            grade_dist = g.get("grade_distribution", {})
            if grade_dist:
                print("Grade distribution:")
                for grade in ["A", "B", "C", "D"]:
                    count = grade_dist.get(grade, 0)
                    if count > 0:
                        emoji = "🌟" if grade == "A" else "⭐" if grade == "B" else "📊" if grade == "C" else "📉"
                        print(f"  {emoji} {grade}: {count}")
        print()
    
    # Trends
    trends = check_trends()
    if trends.get("status") != "no_data":
        print("📈 RECENT TRENDS (7 days)")
        print("-" * 70)
        print(f"Items analyzed: {trends['total_items_analyzed']}")
        
        top_ents = trends.get("top_entities", [])
        if top_ents:
            print("\nTop entities:")
            for ent in top_ents:
                print(f"  • {ent['entity']}: {ent['count']} mentions")
        
        emerging = trends.get("emerging_topics", [])
        if emerging:
            print("\n🔥 Emerging topics:")
            for topic in emerging[:3]:
                print(f"  • {topic['entity']} ({topic['recent_count']} recent vs {topic['older_count']} baseline)")
        
        missing = trends.get("missing_regions", [])
        if missing:
            print(f"\n⚠️  Coverage gaps: {len(missing)} major regions not covered")
            print(f"   Missing: {', '.join(missing[:5])}")
        
        recs = trends.get("recommendations", [])
        if recs:
            print("\n💡 Recommendations:")
            for rec in recs[:3]:
                print(f"  • {rec}")
        print()
    
    # Flagged items
    flagged = check_flagged_items()
    if flagged:
        print("🚩 ITEMS NEEDING REVIEW")
        print("-" * 70)
        for item in flagged[:5]:
            print(f"\n{item['title']}")
            print(f"  ID: {item['item_id']}")
            print(f"  Confidence: {item['confidence']}")
            if item.get('flags'):
                print(f"  Flags: {', '.join(item['flags'][:3])}")
        print()
    
    print("=" * 70)
    print()
    
    # Exit code based on health
    has_issues = (
        collection.get("failed_sources", 0) > 0 or
        len(flagged) > 0 or
        collection.get("status") != "ok"
    )
    
    sys.exit(1 if has_issues else 0)


if __name__ == "__main__":
    main()
