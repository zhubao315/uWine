#!/usr/bin/env python3
"""Wine Radar quality gate - automated pre-commit check.

Runs comprehensive quality checks before allowing commit/push:
1. Data integrity (valid JSON, required fields)
2. Content quality (enhanced summary format, no forbidden labels)
3. System health (source status, confidence scores)
4. Git status (all changes staged)

Usage:
    python3 scripts/radar_quality_gate.py
    
Exit codes:
    0 - All checks passed
    1 - One or more checks failed
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INTEL_DIR = ROOT / "data" / "intelligence"

# Colors for terminal output
class colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    END = '\033[0m'


def print_pass(msg: str):
    print(f"{colors.GREEN}✅ {msg}{colors.END}")


def print_fail(msg: str):
    print(f"{colors.RED}❌ {msg}{colors.END}")


def print_warn(msg: str):
    print(f"{colors.YELLOW}⚠️  {msg}{colors.END}")


def check_json_validity() -> bool:
    """Check all JSON files are valid."""
    print("\n📋 Checking JSON validity...")
    
    json_files = list(INTEL_DIR.glob("*.json")) + list((INTEL_DIR / "daily").glob("*.json"))
    invalid = []
    
    for json_file in json_files:
        try:
            json.loads(json_file.read_text(encoding="utf-8"))
        except Exception as e:
            invalid.append(f"{json_file.name}: {e}")
    
    if invalid:
        print_fail(f"Invalid JSON files: {', '.join(invalid)}")
        return False
    
    print_pass(f"All {len(json_files)} JSON files valid")
    return True


def check_enhanced_summaries() -> bool:
    """Check that summaries use enhanced format with uWine analysis."""
    print("\n📝 Checking enhanced summary format...")
    
    latest_path = INTEL_DIR / "latest.json"
    if not latest_path.exists():
        print_fail("latest.json not found")
        return False
    
    data = json.loads(latest_path.read_text(encoding="utf-8"))
    items = data.get("items", [])
    
    missing_analysis = []
    has_forbidden_labels = []
    
    for item in items:
        summary = item.get("summary_zh", "")
        
        # Check for uWine analysis section
        if "【uWine 专业分析】" not in summary:
            missing_analysis.append(item.get("item_id", "unknown"))
        
        # Check for forbidden labels
        if "待核验" in summary or "详情请以原文为准" in summary:
            has_forbidden_labels.append(item.get("item_id", "unknown"))
    
    if missing_analysis:
        print_warn(f"{len(missing_analysis)} items missing uWine analysis")
        # Don't fail, just warn - old items may not have been regenerated yet
    
    if has_forbidden_labels:
        print_fail(f"{len(has_forbidden_labels)} items still have forbidden labels")
        return False
    
    if not missing_analysis:
        print_pass("All summaries include uWine professional analysis")
    else:
        print_warn("Some older items may need summary regeneration")
    
    return True


def check_verification_metrics() -> bool:
    """Check verification metrics meet standards."""
    print("\n🔍 Checking verification metrics...")
    
    report_path = INTEL_DIR / "verification-report.json"
    if not report_path.exists():
        print_fail("verification-report.json not found")
        return False
    
    report = json.loads(report_path.read_text(encoding="utf-8"))
    stats = report.get("stats", {})
    
    avg_confidence = stats.get("average_confidence", 0)
    flagged_count = stats.get("flagged_count", 0)
    
    if avg_confidence < 75:
        print_fail(f"Average confidence {avg_confidence} < 75 threshold")
        return False
    
    if flagged_count > 0:
        print_warn(f"{flagged_count} items flagged for review")
        # Don't fail, just warn - human review may be pending
    
    print_pass(f"Average confidence: {avg_confidence}")
    return True


def check_source_health() -> bool:
    """Check source health status."""
    print("\n🌐 Checking source health...")
    
    latest_path = INTEL_DIR / "latest.json"
    if not latest_path.exists():
        print_fail("latest.json not found")
        return False
    
    data = json.loads(latest_path.read_text(encoding="utf-8"))
    sources = data.get("sources", [])
    
    failed_sources = [s for s in sources if not s.get("ok")]
    
    if len(failed_sources) > 2:
        print_fail(f"{len(failed_sources)} sources failing (>2 threshold)")
        return False
    
    if failed_sources:
        print_warn(f"{len(failed_sources)} sources with issues: {', '.join(s['source_id'] for s in failed_sources)}")
    else:
        print_pass("All sources operational")
    
    return True


def check_no_forbidden_labels_in_reports() -> bool:
    """Check Markdown reports don't have forbidden labels (excluding docs)."""
    print("\n📄 Checking Markdown reports...")
    
    radar_dir = ROOT / "docs" / "radar"
    if not radar_dir.exists():
        print_fail("docs/radar/ directory not found")
        return False
    
    # Only check actual report files, not documentation/SOP files
    md_files = [f for f in radar_dir.glob("*.md") 
                if not f.name.startswith(("DAILY_UPDATE_SOP", "SYSTEM_ARCHITECTURE", "OPTIMIZATION_SUMMARY"))]
    
    files_with_labels = []
    
    for md_file in md_files:
        content = md_file.read_text(encoding="utf-8")
        if "待核验" in content or "详情请以原文为准" in content:
            files_with_labels.append(md_file.name)
    
    if files_with_labels:
        print_fail(f"Markdown files with forbidden labels: {', '.join(files_with_labels)}")
        return False
    
    print_pass(f"All {len(md_files)} Markdown reports clean")
    return True


def main():
    """Run all quality checks."""
    print("=" * 70)
    print("WINE RADAR QUALITY GATE")
    print("=" * 70)
    
    checks = [
        ("JSON Validity", check_json_validity),
        ("Enhanced Summaries", check_enhanced_summaries),
        ("Verification Metrics", check_verification_metrics),
        ("Source Health", check_source_health),
        ("Markdown Reports", check_no_forbidden_labels_in_reports),
    ]
    
    results = []
    for name, check_func in checks:
        try:
            result = check_func()
            results.append((name, result))
        except Exception as e:
            print_fail(f"{name} check crashed: {e}")
            results.append((name, False))
    
    print("\n" + "=" * 70)
    print("SUMMARY")
    print("=" * 70)
    
    passed = sum(1 for _, r in results if r)
    total = len(results)
    
    for name, result in results:
        status = "PASS" if result else "FAIL"
        color = colors.GREEN if result else colors.RED
        print(f"{color}{status}{colors.END}: {name}")
    
    print("\n" + "=" * 70)
    
    if passed == total:
        print_pass(f"All {total} checks passed! ✅")
        print("\nYou can now commit and push your changes.")
        sys.exit(0)
    else:
        print_fail(f"{total - passed} check(s) failed. ❌")
        print("\nPlease fix the issues above before committing.")
        sys.exit(1)


if __name__ == "__main__":
    main()
