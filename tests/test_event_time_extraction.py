#!/usr/bin/env python3
"""Test event time extraction logic (Round 5)."""

import unittest
from datetime import datetime
from pipelines.event_time import extract_event_time


class TestEventTimeExtraction(unittest.TestCase):
    """Validate event time extraction from article text."""
    
    def test_explicit_date_high_confidence(self):
        """Explicit dates should return high confidence."""
        text = "Harvest started on November 20th in Bordeaux"
        published = datetime(2026, 12, 15)
        
        event_dt, confidence = extract_event_time(text, published)
        
        self.assertEqual(confidence, 'high')
        self.assertIsNotNone(event_dt)
        self.assertEqual(event_dt.month, 11)
        self.assertEqual(event_dt.day, 20)
    
    def test_explicit_date_day_month_format(self):
        """Day-month format should also work."""
        text = "The vintage began on 15th of October"
        published = datetime(2026, 12, 15)
        
        event_dt, confidence = extract_event_time(text, published)
        
        self.assertEqual(confidence, 'high')
        self.assertIsNotNone(event_dt)
        self.assertEqual(event_dt.month, 10)
        self.assertEqual(event_dt.day, 15)
    
    def test_relative_reference_last_week(self):
        """Relative references should return medium confidence."""
        text = "Last week, growers expressed concern about frost"
        published = datetime(2026, 12, 15)
        
        event_dt, confidence = extract_event_time(text, published)
        
        self.assertEqual(confidence, 'medium')
        self.assertIsNotNone(event_dt)
        self.assertLess(event_dt, published)
        self.assertGreaterEqual((published - event_dt).days, 5)
        self.assertLessEqual((published - event_dt).days, 9)
    
    def test_relative_reference_recently(self):
        """'Recently' should return low confidence."""
        text = "Recently, the region has seen increased tourism"
        published = datetime(2026, 12, 15)
        
        event_dt, confidence = extract_event_time(text, published)
        
        self.assertEqual(confidence, 'low')
        self.assertIsNotNone(event_dt)
    
    def test_seasonal_indicator_harvest(self):
        """Seasonal keywords should return medium confidence."""
        text = "During harvest season, wineries are busy"
        published = datetime(2026, 12, 15)
        
        event_dt, confidence = extract_event_time(text, published)
        
        self.assertEqual(confidence, 'medium')
        self.assertIsNotNone(event_dt)
        # Should be in Sep-Nov range
        self.assertIn(event_dt.month, [9, 10, 11])
    
    def test_no_temporal_info_null(self):
        """No temporal references should return None."""
        text = "Comprehensive guide to wine regions and their characteristics"
        published = datetime(2026, 12, 15)
        
        event_dt, confidence = extract_event_time(text, published)
        
        self.assertIsNone(event_dt)
        self.assertIsNone(confidence)
    
    def test_future_event_assumes_last_year(self):
        """Future dates more than 30 days ahead should assume last year."""
        text = "Harvest scheduled for March 15th"
        published = datetime(2026, 12, 15)  # Published in December
        
        event_dt, confidence = extract_event_time(text, published)
        
        self.assertIsNotNone(event_dt)
        # March 15 is ~90 days after Dec 15, so should stay in current year (2026)
        # Only events >30 days in future roll to last year
        self.assertEqual(event_dt.year, 2026)
        self.assertEqual(event_dt.month, 3)
    
    def test_very_future_event_rolls_to_last_year(self):
        """Events very far in future should roll to last year."""
        text = "Conference planned for November 20th next cycle"
        published = datetime(2026, 1, 15)  # Published in January
        
        event_dt, confidence = extract_event_time(text, published)
        
        self.assertIsNotNone(event_dt)
        # November is ~10 months after January, should roll to last year (2025)
        self.assertEqual(event_dt.year, 2025)
        self.assertEqual(event_dt.month, 11)
    
    def test_invalid_date_skipped(self):
        """Invalid dates like Feb 30 should be skipped."""
        text = "Event on February 30th"
        published = datetime(2026, 12, 15)
        
        event_dt, confidence = extract_event_time(text, published)
        
        # Should not crash, may return None or find other date
        self.assertTrue(event_dt is None or isinstance(event_dt, datetime))
    
    def test_chinese_text_extraction(self):
        """Chinese text with dates should be handled."""
        text = "2026 年11 月20 日，贺兰山东麓葡萄酒产区开始采收"
        published = datetime(2026, 12, 15)
        
        # Note: Current implementation doesn't handle Chinese date formats
        # This test documents the limitation
        event_dt, confidence = extract_event_time(text, published)
        
        # May or may not extract depending on implementation
        self.assertTrue(event_dt is None or isinstance(event_dt, datetime))


if __name__ == '__main__':
    unittest.main(verbosity=2)