#!/usr/bin/env python3
"""
Event Time Extraction Module (Round 5)

Extracts event occurrence time from intelligence item text using NLP techniques.
Supports explicit dates, relative references, and seasonal indicators.

Usage:
    from pipelines.event_time import extract_event_time
    
    event_dt, confidence = extract_event_time(text, published_date)
"""

import re
from datetime import datetime, timedelta
from typing import Tuple, Optional


# Month name to number mapping
MONTH_MAP = {
    'january': 1, 'february': 2, 'march': 3, 'april': 4,
    'may': 5, 'june': 6, 'july': 7, 'august': 8,
    'september': 9, 'october': 10, 'november': 11, 'december': 12
}


def extract_event_time(text: str, published_date: datetime) -> Tuple[Optional[datetime], Optional[str]]:
    """
    Extract event occurrence time from article text.
    
    Args:
        text: Article title + summary/content
        published_date: When the article was published (reference point)
        
    Returns:
        (event_datetime, confidence_level)
        - event_datetime: ISO datetime or None if not found
        - confidence_level: 'high' | 'medium' | 'low' | 'inferred' | None
        
    Examples:
        >>> text = "Harvest started on November 20th in Bordeaux"
        >>> published = datetime(2026, 12, 15)
        >>> event_dt, conf = extract_event_time(text, published)
        >>> print(event_dt.month, event_dt.day, conf)
        11 20 high
    """
    
    # Pattern 1: Explicit dates with month names
    # "November 20", "20th of November", "on Nov 20"
    #
    # The day capture must NOT be followed by another digit: without the
    # lookahead, "December 2026" matches as month=December day=20 (taking the
    # first two digits of the year), fabricating a date that appears nowhere
    # in the text. Caught on real CI-collected data, not in unit tests.
    explicit_patterns = [
        # Month Day format: "November 20", "Nov 20th" — but not "December 2026"
        (r'(January|February|March|April|May|June|July|August|September|October|November|December)\s+(\d{1,2})(?:st|nd|rd|th)?(?!\d)', 'month_day'),
        # Day Month format: "20th of November", "20 November" — day must be a
        # complete number, not a year prefix ("2026 November" is not a date).
        (r'(\d{1,2})(?:st|nd|rd|th)?\s+(?:of\s+)?(January|February|March|April|May|June|July|August|September|October|November|December)(?!\d)', 'day_month'),
    ]
    
    for pattern, format_type in explicit_patterns:
        matches = re.finditer(pattern, text, re.IGNORECASE)
        for match in matches:
            try:
                if format_type == 'month_day':
                    month_str, day_str = match.group(1), match.group(2)
                    month = MONTH_MAP[month_str.lower()]
                    day = int(day_str)
                else:  # day_month
                    day_str, month_str = match.group(1), match.group(2)
                    day = int(day_str)
                    month = MONTH_MAP[month_str.lower()]
                
                # Validate date range
                if not (1 <= day <= 31 and 1 <= month <= 12):
                    continue
                
                # Assume current year or previous if future
                try:
                    event_date = datetime(published_date.year, month, day)
                    # If event is more than 30 days in the future relative to publication, assume last year
                    if event_date > published_date + timedelta(days=30):
                        event_date = event_date.replace(year=published_date.year - 1)
                except ValueError:
                    # Invalid date (e.g., Feb 30), skip
                    continue
                
                return (event_date, "high")
                
            except (KeyError, ValueError, IndexError):
                continue
    
    # Pattern 2: Relative references — recorded as a *window*, not a timestamp.
    #
    # "This week's tasting challenge" tells us the piece is recent relative to
    # publication; it does not identify a moment. Emitting a precise datetime
    # (down to the second, inherited from published_at) would present an invented
    # instant as fact, so we return null and let the caller store the window.
    RELATIVE_WINDOWS = {
        r'this\s+week': ('medium', 7),
        r'last\s+week': ('medium', 14),
        r'this\s+month': ('medium', 30),
        r'last\s+month': ('medium', 60),
        r'recently': ('low', 30),
    }

    text_lower = text.lower()
    for pattern, (confidence, days_ago) in RELATIVE_WINDOWS.items():
        if re.search(pattern, text_lower):
            return (None, f"window:{days_ago}d:{confidence}")
    
    # Pattern 3: Seasonal indicators — NOT used to populate event_at.
    #
    # A seasonal keyword ("harvest", "vintage") tells us about a recurring
    # phase of the wine year, not when *this* article's event happened. Emitting
    # a synthesised mid-season date here would fabricate a timestamp — the exact
    # failure mode this field exists to prevent. We therefore leave event_at null
    # and only record that a seasonal signal was present, for editorial triage.
    SEASONAL_KEYWORDS = {
        'harvest|vintage|picking|crush': ('autumn',),
        'spring|budding|flowering|vine flowering': ('spring',),
        'summer|veraison': ('summer',),
        'winter|dormancy|pruning': ('winter',),
    }

    text_lower = text.lower()
    for keywords, _ in SEASONAL_KEYWORDS.items():
        if any(kw in text_lower for kw in keywords.split('|')):
            return (None, "seasonal-only")

    # No event time found
    return (None, None)


def batch_extract_event_times(items: list) -> dict:
    """
    Extract event times for a batch of intelligence items.
    
    Args:
        items: List of intelligence item dicts
        
    Returns:
        Dict mapping item_id to (event_dt, confidence) tuple
    """
    results = {}
    
    for item in items:
        # Build text from available fields
        text_parts = [
            item.get('title', ''),
            item.get('summary_excerpt', ''),
            item.get('summary_zh', '') or '',
        ]
        text = ' '.join(filter(None, text_parts))
        
        # Parse published date
        try:
            published_str = item['published_at'].replace('Z', '+00:00')
            published_dt = datetime.fromisoformat(published_str)
        except (KeyError, ValueError):
            results[item['item_id']] = (None, None)
            continue
        
        # Extract event time
        event_dt, confidence = extract_event_time(text, published_dt)
        results[item['item_id']] = (event_dt, confidence)
    
    return results


if __name__ == "__main__":
    # Simple test
    test_cases = [
        ("Harvest started on November 20th in Bordeaux", datetime(2026, 12, 15)),
        ("Recently, producers reported early picking", datetime(2026, 12, 15)),
        ("Comprehensive guide to wine regions", datetime(2026, 12, 15)),
        ("The 2026 vintage looks promising according to experts", datetime(2026, 12, 15)),
    ]
    
    print("Testing event time extraction:")
    print("=" * 60)
    
    for text, published in test_cases:
        event_dt, conf = extract_event_time(text, published)
        print(f"\nText: {text[:50]}...")
        print(f"Published: {published.date()}")
        print(f"Event time: {event_dt.date() if event_dt else 'None'}")
        print(f"Confidence: {conf}")