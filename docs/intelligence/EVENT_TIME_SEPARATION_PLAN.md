# uWine Intelligence Schema Enhancement — Event Time Separation

**Version**: 1.0  
**Date**: 2026-12-17  
**Purpose**: Add independent `event_at` field to distinguish event occurrence from publication/capture times  

---

## Problem Statement

Current schema conflates three distinct temporal concepts:
- **Event time**: When the event actually occurred (e.g., harvest started Nov 20)
- **Publication time**: When the article was published (e.g., Dec 15)
- **Capture time**: When we scraped it (e.g., Dec 17)

**Consequence**: Old articles discovered today get labeled as "new events", misleading users and eroding trust.

---

## Solution: Three-Tier Temporal Model

### New Schema Fields

```json
{
  "id": "intel-20261217-001",
  "title": "Bordeaux harvest starts early due to warm autumn",
  
  // ✅ NEW: Independent event timing
  "event_at": "2026-11-20T00:00:00Z",
  "event_at_confidence": "high",  // high | medium | low | inferred | null
  
  // Existing fields (keep for reference)
  "published_at": "2026-12-15T10:30:00Z",
  "captured_at": "2026-12-17T08:00:00Z",
  "updated_at": "2026-12-17T09:15:00Z"
}
```

### Confidence Levels Explained

| Level | Meaning | Example |
|-------|---------|---------|
| **high** | Explicitly stated in source text | "The harvest began on November 20th" |
| **medium** | Inferred from context clues | "Late harvest season" + regional calendar |
| **low** | Weak inference, uncertain | Article mentions "recently" without specifics |
| **inferred** | Derived from external data source | Weather records indicate harvest window |
| **null** | Cannot determine | No temporal references in article |

---

## Implementation Plan

### Step 1: Update JSON Schema

File: `data/schemas/intelligence.schema.json`

Add new properties:
```json
{
  "properties": {
    "event_at": {
      "type": ["string", "null"],
      "format": "date-time",
      "description": "When the event actually occurred (ISO 8601). Null if unknown."
    },
    "event_at_confidence": {
      "type": ["string", "null"],
      "enum": ["high", "medium", "low", "inferred", null],
      "description": "Confidence level for event_at estimation"
    }
  }
}
```

### Step 2: NLP Extraction Logic

File: `pipelines/intelligence.py` (new function)

```python
import re
from datetime import datetime
from dateutil import parser

def extract_event_time(text: str, published_date: datetime) -> tuple[datetime | None, str]:
    """
    Extract event occurrence time from article text.
    
    Returns:
        (event_datetime, confidence_level)
        - event_datetime: ISO datetime or None if not found
        - confidence_level: 'high' | 'medium' | 'low' | 'inferred' | None
    """
    
    # Pattern 1: Explicit dates ("November 20", "20th of November")
    explicit_patterns = [
        r'(January|February|March|April|May|June|July|August|September|October|November|December)\s+(\d{1,2})(?:st|nd|rd|th)?',
        r'(\d{1,2})(?:st|nd|rd|th)?\s+(January|February|March|April|May|June|July|August|September|October|November|December)',
    ]
    
    for pattern in explicit_patterns:
        matches = re.finditer(pattern, text, re.IGNORECASE)
        for match in matches:
            try:
                # Parse month and day
                if match.group(1).isdigit():
                    day, month = int(match.group(1)), match.group(2)
                else:
                    month, day = match.group(1), int(match.group(2))
                
                # Assume current year or previous if future
                event_date = datetime.strptime(f"{month} {day} {published_date.year}", "%B %d %Y")
                if event_date > published_date:
                    event_date = event_date.replace(year=published_date.year - 1)
                
                return (event_date, "high")
            except:
                continue
    
    # Pattern 2: Relative references ("last week", "recently")
    relative_patterns = {
        r'last\s+week': ('medium', 7),
        r'recently': ('low', 14),
        r'this\s+month': ('medium', 30),
    }
    
    for pattern, (confidence, days_ago) in relative_patterns.items():
        if re.search(pattern, text, re.IGNORECASE):
            event_date = published_date - timedelta(days=days_ago)
            return (event_date, confidence)
    
    # Pattern 3: Seasonal indicators ("harvest season", "spring")
    seasonal_keywords = {
        'harvest': ('September|October|November', 'medium'),
        'spring': ('March|April|May', 'low'),
        'summer': ('June|July|August', 'low'),
    }
    
    for keyword, (months, confidence) in seasonal_keywords.items():
        if keyword in text.lower():
            # Approximate to middle of season
            return (None, confidence)  # Can't pinpoint exact date
    
    # No event time found
    return (None, None)
```

### Step 3: Migration Script for Existing Data

File: `scripts/migrate_event_times.py`

```python
#!/usr/bin/env python3
"""Migrate existing intelligence items to add event_at field."""

import json
from pathlib import Path
from pipelines.intelligence import extract_event_time

def migrate_intelligence_file(filepath: Path):
    """Add event_at field to all items in a JSON file."""
    
    with open(filepath, 'r', encoding='8') as f:
        data = json.load(f)
    
    migrated_count = 0
    
    for item in data.get('items', []):
        # Skip if already has event_at
        if 'event_at' in item and item['event_at'] is not None:
            continue
        
        # Extract from title + content
        text = f"{item.get('title', '')} {item.get('summary', '')}"
        published = datetime.fromisoformat(item['published_at'].replace('Z', '+00:00'))
        
        event_dt, confidence = extract_event_time(text, published)
        
        item['event_at'] = event_dt.isoformat() if event_dt else None
        item['event_at_confidence'] = confidence
        
        migrated_count += 1
    
    # Write back
    with open(filepath, 'w', encoding='8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    
    print(f"✅ Migrated {migrated_count} items in {filepath}")

if __name__ == "__main__":
    intel_dir = Path("data/intelligence")
    for json_file in intel_dir.glob("*.json"):
        migrate_intelligence_file(json_file)
```

### Step 4: UI Display Logic

File: `apps/site/src/components/RadarItemCard.tsx` (or similar)

```tsx
function formatTemporalInfo(item: IntelligenceItem) {
  const parts = [];
  
  // Publication time (always show)
  parts.push(`发布：${formatDate(item.published_at)}`);
  
  // Capture time (show if different from publication)
  if (item.captured_at !== item.published_at) {
    parts.push(`采集：${formatDate(item.captured_at)}`);
  }
  
  // Event time (show if available)
  if (item.event_at) {
    const confidenceLabel = {
      high: '',
      medium: '（推测）',
      low: '（不确定）',
      inferred: '（外部数据）'
    }[item.event_at_confidence] || '';
    
    parts.push(`事件：${formatDate(item.event_at)}${confidenceLabel}`);
  } else {
    parts.push('事件时间：待确认');
  }
  
  return parts.join(' · ');
}
```

---

## Validation Strategy

### Test Cases

1. **Explicit Date Extraction**
   - Input: "The harvest began on November 20th, 2026"
   - Expected: `event_at = 2026-11-20T00:00:00Z`, confidence = "high"

2. **Relative Reference**
   - Input: "Recently, producers reported early picking"
   - Expected: `event_at ≈ published_date - 14 days`, confidence = "low"

3. **No Temporal Info**
   - Input: "Wine trends analysis for 2027"
   - Expected: `event_at = null`, confidence = null

4. **Future Event**
   - Input: "Harvest scheduled for next spring"
   - Expected: `event_at ≈ next March-May`, confidence = "medium"

### Regression Tests

File: `tests/test_event_time_extraction.py`

```python
class TestEventTimeExtraction(unittest.TestCase):
    
    def test_explicit_date_high_confidence(self):
        text = "Harvest started on November 20th in Bordeaux"
        published = datetime(2026, 12, 15)
        
        event_dt, confidence = extract_event_time(text, published)
        
        self.assertEqual(confidence, 'high')
        self.assertEqual(event_dt.month, 11)
        self.assertEqual(event_dt.day, 20)
    
    def test_relative_reference_medium_confidence(self):
        text = "Last week, growers expressed concern"
        published = datetime(2026, 12, 15)
        
        event_dt, confidence = extract_event_time(text, published)
        
        self.assertEqual(confidence, 'medium')
        self.assertIsNotNone(event_dt)
        self.assertLess(event_dt, published)
    
    def test_no_temporal_info_null(self):
        text = "Comprehensive guide to wine regions"
        published = datetime(2026, 12, 15)
        
        event_dt, confidence = extract_event_time(text, published)
        
        self.assertIsNone(event_dt)
        self.assertIsNone(confidence)
```

---

## Migration Checklist

- [ ] Update JSON schema with new fields
- [ ] Implement NLP extraction function
- [ ] Run migration script on existing data
- [ ] Add unit tests for extraction logic
- [ ] Update UI components to display three-tier temporal info
- [ ] Verify no regression in existing functionality
- [ ] Document confidence level meanings for editorial team

---

## Success Criteria

✅ **Zero old articles misidentified as new events**  
✅ **Clear separation between event/publication/capture times in UI**  
✅ **Migration completes without data loss**  
✅ **Test coverage ≥90% for extraction logic**  

---

## Related Documents

- `docs/audit/PRODUCT_AUDIT_2026.md` — Issue #5 identified here
- `docs/audit/NEXT_PHASE_ROADMAP.md` — Task 1.3 scheduled for Week 1
- `data/schemas/intelligence.schema.json` — Target file for schema update

---

**Document Owner**: Data Engineering Team  
**Approval Required**: Yes (schema changes affect downstream consumers)  
**Next Review**: After migration complete + tests passing