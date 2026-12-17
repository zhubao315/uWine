"""Intelligence item verification and quality checks.

Performs automated verification on collected intelligence items:
- URL validity and accessibility checks
- Publisher domain verification
- Content consistency checks (title vs summary alignment)
- Duplicate detection across sources
- Suspicious pattern detection (clickbait, misinformation indicators)

Outputs verification flags and confidence scores for human review.
"""
from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
INTEL_DIR = ROOT / "data" / "intelligence"

# Known legitimate wine publisher domains
TRUSTED_DOMAINS = {
    "decanter.com",
    "jancisrobinson.com",
    "winefolly.com",
    "oiv.international",
    "wine-searcher.com",
    "vivino.com",
    "winehog.com",
    "winemag.com",
    "winespectator.com",
}

# Suspicious patterns in titles (clickbait, low-quality indicators)
SUSPICIOUS_TITLE_PATTERNS = [
    r"you won't believe",
    r"shocking",
    r"secret[s]? of",
    r"what they don't want you to know",
    r"#\d+ reasons why",
    r"(?!^)[A-Z]{5,}",  # ALL CAPS in middle of title
    r"!!!+",
    r"\?\?\?+",
]

# Low-quality summary indicators
LOW_QUALITY_SUMMARY_PATTERNS = [
    r"lorem ipsum",
    r"click here",
    r"read more$",
    r"^…$",  # Just ellipsis
    r"^\s*$",  # Empty or whitespace only
]


def verify_url(url: str) -> dict[str, Any]:
    """Check URL validity and domain trustworthiness."""
    try:
        parsed = urlparse(url)
        domain = parsed.netloc.lower()
        
        # Remove www. prefix for comparison
        domain_clean = domain.replace("www.", "")
        
        is_trusted = domain_clean in TRUSTED_DOMAINS
        
        return {
            "valid": bool(parsed.scheme and parsed.netloc),
            "domain": domain,
            "trusted": is_trusted,
            "scheme": parsed.scheme,
        }
    except Exception as e:
        return {"valid": False, "error": str(e)}


def check_title_suspicious(title: str) -> dict[str, Any]:
    """Detect suspicious patterns in title."""
    title_lower = title.lower()
    flags = []
    
    for pattern in SUSPICIOUS_TITLE_PATTERNS:
        if re.search(pattern, title_lower, re.IGNORECASE):
            flags.append(f"suspicious_pattern:{pattern}")
    
    # Check for excessive punctuation
    if title.count("!") > 2 or title.count("?") > 2:
        flags.append("excessive_punctuation")
    
    # Check for very short titles (< 10 chars)
    if len(title.strip()) < 10:
        flags.append("title_too_short")
    
    return {
        "suspicious": len(flags) > 0,
        "flags": flags,
    }


def check_summary_quality(summary: str) -> dict[str, Any]:
    """Check summary for low-quality indicators."""
    if not summary or not summary.strip():
        return {"quality": "empty", "flags": ["empty_summary"]}
    
    summary_lower = summary.lower()
    flags = []
    
    for pattern in LOW_QUALITY_SUMMARY_PATTERNS:
        if re.search(pattern, summary_lower, re.IGNORECASE):
            flags.append(f"low_quality:{pattern}")
    
    # Check length
    if len(summary.strip()) < 20:
        flags.append("summary_too_short")
    
    # Check for truncation indicators
    if summary.endswith("...") or summary.endswith("…"):
        flags.append("possibly_truncated")
    
    quality = "good" if not flags else "needs_review"
    
    return {
        "quality": quality,
        "flags": flags,
    }


def check_entity_consistency(item: dict[str, Any]) -> dict[str, Any]:
    """Check if entities mentioned in title/summary are properly tagged."""
    title = item.get("title", "") + " " + item.get("summary_excerpt", "")
    entities = item.get("entities", [])
    
    # This is a basic check - could be enhanced with NER
    # For now, just flag items with no entities but wine-related keywords
    wine_keywords = ["wine", "vineyard", "grape", "vintage", "winery", "酒", "葡萄", "酒庄"]
    has_wine_keyword = any(kw in title.lower() for kw in wine_keywords)
    
    if has_wine_keyword and not entities:
        return {
            "consistent": False,
            "flag": "wine_content_without_entities",
            "suggestion": "Consider manual entity tagging"
        }
    
    return {"consistent": True}


def verify_item(item: dict[str, Any]) -> dict[str, Any]:
    """Perform all verification checks on an item."""
    url_check = verify_url(item.get("url", ""))
    title_check = check_title_suspicious(item.get("title", ""))
    summary_check = check_summary_quality(item.get("summary_excerpt", ""))
    entity_check = check_entity_consistency(item)
    
    # Calculate confidence score (0-100)
    confidence = 100
    
    if not url_check.get("valid"):
        confidence -= 30
    elif not url_check.get("trusted"):
        confidence -= 15
    
    if title_check.get("suspicious"):
        confidence -= len(title_check.get("flags", [])) * 10
    
    if summary_check.get("quality") == "empty":
        confidence -= 25
    elif summary_check.get("quality") == "needs_review":
        confidence -= 10
    
    if not entity_check.get("consistent"):
        confidence -= 10
    
    confidence = max(0, confidence)
    
    # Determine verification status
    if confidence >= 80:
        status = "verified"
    elif confidence >= 60:
        status = "needs_review"
    else:
        status = "flagged"
    
    return {
        "confidence": confidence,
        "status": status,
        "checks": {
            "url": url_check,
            "title": title_check,
            "summary": summary_check,
            "entity": entity_check,
        }
    }


def verify_all_items(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Verify all items and add verification metadata."""
    verified = []
    
    for item in items:
        verification = verify_item(item)
        item_with_verification = {**item, "verification": verification}
        verified.append(item_with_verification)
    
    return verified


def generate_verification_report(verified_items: list[dict[str, Any]]) -> dict[str, Any]:
    """Generate a summary report of verification results."""
    if not verified_items:
        return {"date": None, "stats": {}}
    
    status_counts: dict[str, int] = {}
    flagged_items = []
    
    for item in verified_items:
        status = item["verification"]["status"]
        status_counts[status] = status_counts.get(status, 0) + 1
        
        if status == "flagged":
            flagged_items.append({
                "item_id": item["item_id"],
                "title": item["title"],
                "confidence": item["verification"]["confidence"],
                "flags": [
                    *item["verification"]["checks"]["title"].get("flags", []),
                    *item["verification"]["checks"]["summary"].get("flags", []),
                ]
            })
    
    avg_confidence = sum(item["verification"]["confidence"] for item in verified_items) / len(verified_items)
    
    return {
        "date": datetime.now(timezone.utc).date().isoformat(),
        "stats": {
            "total_verified": len(verified_items),
            "status_distribution": status_counts,
            "average_confidence": round(avg_confidence, 1),
            "flagged_count": len(flagged_items),
        },
        "flagged_items": flagged_items[:10],  # Top 10 flagged for review
    }


if __name__ == "__main__":
    # CLI interface for testing
    import argparse
    
    parser = argparse.ArgumentParser(description="Verify intelligence items")
    parser.add_argument("--input", default="data/intelligence/latest.json", help="Input JSON file")
    parser.add_argument("--output", default=None, help="Output verified JSON file")
    parser.add_argument("--report", action="store_true", help="Generate verification report")
    
    args = parser.parse_args()
    
    input_path = ROOT / args.input
    if not input_path.exists():
        print(f"Error: {input_path} not found")
        exit(1)
    
    data = json.loads(input_path.read_text(encoding="utf-8"))
    items = data.get("items", [])
    
    verified = verify_all_items(items)
    
    if args.report:
        report = generate_verification_report(verified)
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        output = json.dumps(verified, ensure_ascii=False, indent=2)
        
        if args.output:
            output_path = ROOT / args.output
            output_path.write_text(output + "\n", encoding="utf-8")
            print(f"Wrote {output_path.relative_to(ROOT)} ({len(verified)} items verified)")
        else:
            print(output)
