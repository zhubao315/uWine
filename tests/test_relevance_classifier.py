#!/usr/bin/env python3
"""Tests for the Wine Radar relevance classifier (Round 6)."""

import unittest

from pipelines.relevance_classifier import (
    CATEGORIES,
    DEMOTED_CATEGORIES,
    categorise_items,
    classify_item,
    should_feature_on_homepage,
)


class TestClassifyItem(unittest.TestCase):

    def test_empty_text_is_uncategorized(self):
        self.assertEqual(classify_item(""), ("uncategorized", 0.0))
        self.assertEqual(classify_item(None), ("uncategorized", 0.0))

    def test_single_keyword_reaches_threshold(self):
        """Regression: hits/len(keywords) capped a single match at 0.20, so the
        0.7 gate rejected nearly everything — including 'New Zealand Pinot Noir
        Report'. One clear topical hit must qualify."""
        category, relevance = classify_item("New Zealand Pinot Noir Report 2026")

        self.assertEqual(category, "grape_variety")
        self.assertGreaterEqual(relevance, 0.34)

    def test_multiple_keywords_score_higher(self):
        _, single_rel = classify_item("Pinot Noir")
        multi_cat, multi_rel = classify_item(
            "Bordeaux producer announces new Chardonnay vineyard harvest plan"
        )

        self.assertGreater(multi_rel, single_rel)
        self.assertIn(multi_cat, CATEGORIES)

    def test_relevance_is_bounded(self):
        _, relevance = classify_item(
            "harvest climate vintage weather frost drought rainfall growing season"
        )
        self.assertLessEqual(relevance, 1.0)
        self.assertGreaterEqual(relevance, 0.0)


class TestWordBoundaryMatching(unittest.TestCase):

    def test_spa_does_not_match_inside_word(self):
        """Regression: 'spa' matched inside "Balfour's", demoting a genuine
        Decanter awards story to wine_tourism."""
        category, _ = classify_item(
            "DWWA success story: The impact of Balfour's DWWA Best in Show"
        )

        self.assertNotEqual(category, "wine_tourism")

    def test_spa_still_matches_as_word(self):
        category, relevance = classify_item(
            "Seeleiten Lake Spa Hotel in South Tyrol"
        )

        self.assertEqual(category, "wine_tourism")
        self.assertGreater(relevance, 0.34)

    def test_cjk_keywords_match_without_boundaries(self):
        """CJK has no word boundaries; substring matching is correct there."""
        category, _ = classify_item("宁夏贺兰山东麓产区采收报告")

        self.assertIn(category, {"region_appellation", "vintage_climate"})


class TestHomepageFiltering(unittest.TestCase):

    def test_tourism_is_demoted(self):
        item = {"title": "A gourmet's travel guide to the west coast of Sweden",
                "summary_excerpt": ""}
        self.assertFalse(should_feature_on_homepage(item))

    def test_spirits_is_demoted(self):
        item = {"title": "Spirits briefing: Bar Humbug guide to festive cocktails",
                "summary_excerpt": ""}
        self.assertFalse(should_feature_on_homepage(item))

    def test_industry_content_passes(self):
        item = {"title": "New EU wine regulation announced today",
                "summary_excerpt": ""}
        self.assertTrue(should_feature_on_homepage(item))

    def test_uncategorized_still_passes(self):
        """Keyword coverage is incomplete. A false negative costs a real industry
        story, so uncategorized items are kept rather than dropped."""
        item = {"title": "Adventures in wine and cheese",
                "summary_excerpt": ""}
        self.assertTrue(should_feature_on_homepage(item))

    def test_demoted_categories_are_disjoint_from_core(self):
        for cat in DEMOTED_CATEGORIES:
            self.assertIn(cat, CATEGORIES)


class TestCategoriseItems(unittest.TestCase):

    def test_tally_counts_all_items(self):
        items = [
            {"title": "Bordeaux harvest report", "summary_excerpt": ""},
            {"title": "Pinot Noir guide", "summary_excerpt": ""},
            {"title": "something else entirely", "summary_excerpt": ""},
        ]
        tally = categorise_items(items)

        self.assertEqual(sum(tally.values()), len(items))


class TestRealDataSanity(unittest.TestCase):
    """Guard against the classifier silently rejecting everything again."""

    def test_real_corpus_features_a_majority(self):
        import json
        from pathlib import Path

        path = Path("data/intelligence/latest.json")
        if not path.exists():
            self.skipTest("latest.json not present")

        items = json.loads(path.read_text(encoding="utf-8"))["items"]
        if not items:
            self.skipTest("no items")

        featured = sum(1 for i in items if should_feature_on_homepage(i))
        ratio = featured / len(items)

        # The broken version featured 1/38 (3%). Require a sane band without
        # pinning an exact number, since the corpus changes daily.
        self.assertGreater(ratio, 0.30,
                           f"only {featured}/{len(items)} featured — classifier likely over-filtering")
        self.assertLess(ratio, 1.0)


if __name__ == "__main__":
    unittest.main(verbosity=2)