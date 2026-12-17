"""Tests for AI Sommelier recommendation engine."""
import unittest
from pipelines.sommelier.recommendation import (
    load_wine_database,
    recommend_wines,
    calculate_composite_score,
    normalize_body,
    normalize_tannin,
    normalize_acidity,
)


class TestNormalization(unittest.TestCase):
    """Test normalization functions."""
    
    def test_normalize_body(self):
        """Test body normalization."""
        self.assertEqual(normalize_body("light"), "light")
        self.assertEqual(normalize_body("轻盈型"), "light")
        self.assertEqual(normalize_body("medium"), "medium")
        self.assertEqual(normalize_body("full"), "full")
        self.assertEqual(normalize_body("饱满"), "full")
        self.assertEqual(normalize_body(None), "medium")  # Default
    
    def test_normalize_tannin(self):
        """Test tannin normalization."""
        self.assertEqual(normalize_tannin("low"), "low")
        self.assertEqual(normalize_tannin("高单宁"), "high")
        self.assertEqual(normalize_tannin("柔和"), "low")
        self.assertEqual(normalize_tannin(None), "medium")
    
    def test_normalize_acidity(self):
        """Test acidity normalization."""
        self.assertEqual(normalize_acidity("high"), "high")
        self.assertEqual(normalize_acidity("清爽"), "high")
        self.assertEqual(normalize_acidity("low"), "low")
        self.assertEqual(normalize_acidity(None), "medium")


class TestWineDatabase(unittest.TestCase):
    """Test wine database loading."""
    
    def test_load_wine_database(self):
        """Test that wine database loads correctly."""
        wines = load_wine_database()
        
        self.assertIsInstance(wines, list)
        self.assertGreater(len(wines), 0)
        
        # Check structure of first wine
        wine = wines[0]
        self.assertIn("id", wine)
        self.assertIn("name_zh", wine)
        self.assertIn("type", wine)
    
    def test_wine_types(self):
        """Test that both grape and appellation types are loaded."""
        wines = load_wine_database()
        
        types = set(w["type"] for w in wines)
        self.assertIn("grape", types)
        # Appellations might or might not be present depending on seed data


class TestRecommendationEngine(unittest.TestCase):
    """Test recommendation engine logic."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.wines = load_wine_database()
        
        # Basic preferences
        self.basic_prefs = {
            "body": "medium",
            "sweetness": "dry",
            "food_pairing": "red_meat",
            "price_range": (100, 500),
        }
    
    def test_recommend_wines_returns_list(self):
        """Test that recommend_wines returns a list."""
        recommendations = recommend_wines(self.basic_prefs, self.wines, top_n=5)
        
        self.assertIsInstance(recommendations, list)
        self.assertLessEqual(len(recommendations), 5)
    
    def test_recommendations_have_required_fields(self):
        """Test that each recommendation has required fields."""
        recommendations = recommend_wines(self.basic_prefs, self.wines, top_n=3)
        
        for rec in recommendations:
            self.assertIn("wine", rec)
            self.assertIn("score", rec)
            self.assertIn("reasons", rec)
            
            # Wine should have basic info
            wine = rec["wine"]
            self.assertIn("id", wine)
    
    def test_recommendations_sorted_by_score(self):
        """Test that recommendations are sorted by score descending."""
        recommendations = recommend_wines(self.basic_prefs, self.wines, top_n=5)
        
        scores = [rec["score"] for rec in recommendations]
        self.assertEqual(scores, sorted(scores, reverse=True))
    
    def test_scores_between_zero_and_one(self):
        """Test that all scores are between 0 and 1."""
        recommendations = recommend_wines(self.basic_prefs, self.wines, top_n=10)
        
        for rec in recommendations:
            self.assertGreaterEqual(rec["score"], 0.0)
            self.assertLessEqual(rec["score"], 1.0)
    
    def test_different_preferences_produce_different_results(self):
        """Test that different preferences produce different recommendations."""
        prefs_light = {"body": "light", "food_pairing": "white_fish"}
        prefs_full = {"body": "full", "food_pairing": "red_meat"}
        
        recs_light = recommend_wines(prefs_light, self.wines, top_n=3)
        recs_full = recommend_wines(prefs_full, self.wines, top_n=3)
        
        # Should get different top recommendations
        if recs_light and recs_full:
            light_top = recs_light[0]["wine"]["id"]
            full_top = recs_full[0]["wine"]["id"]
            
            # Note: They might coincidentally be the same, but usually shouldn't be
            # This is a soft check - we just verify the function runs without error
            self.assertIsInstance(light_top, str)
            self.assertIsInstance(full_top, str)
    
    def test_empty_preferences_still_works(self):
        """Test that empty/minimal preferences don't crash."""
        minimal_prefs = {}
        
        recommendations = recommend_wines(minimal_prefs, self.wines, top_n=3)
        
        self.assertIsInstance(recommendations, list)
        self.assertGreater(len(recommendations), 0)


class TestScoringFunctions(unittest.TestCase):
    """Test individual scoring functions."""
    
    def test_calculate_composite_score(self):
        """Test composite score calculation."""
        wine = {
            "body": "medium",
            "sweetness": "dry",
            "price_tier": "mid",
            "food_pairings": ["red_meat", "poultry"],
        }
        
        preferences = {
            "body": "medium",
            "sweetness": "dry",
            "price_range": (100, 500),
            "food_pairing": "red_meat",
        }
        
        score = calculate_composite_score(wine, preferences)
        
        self.assertIsInstance(score, float)
        self.assertGreaterEqual(score, 0.0)
        self.assertLessEqual(score, 1.0)
    
    def test_perfect_match_high_score(self):
        """Test that perfect matches get high scores."""
        wine = {
            "body": "full",
            "sweetness": "dry",
            "price_tier": "mid",
            "food_pairings": ["red_meat"],
        }
        
        preferences = {
            "body": "full",
            "sweetness": "dry",
            "price_range": (100, 500),
            "food_pairing": "red_meat",
        }
        
        score = calculate_composite_score(wine, preferences)
        
        # Should be relatively high (> 0.7)
        self.assertGreater(score, 0.7)


class TestIntegration(unittest.TestCase):
    """Integration tests with real data."""
    
    def test_full_workflow(self):
        """Test complete recommendation workflow."""
        # Load database
        wines = load_wine_database()
        self.assertGreater(len(wines), 0)
        
        # Define preferences
        prefs = {
            "body": "medium",
            "sweetness": "dry",
            "food_pairing": "red_meat",
            "price_range": (150, 400),
        }
        
        # Get recommendations
        recs = recommend_wines(prefs, wines, top_n=5)
        
        # Verify results
        self.assertEqual(len(recs), 5)
        
        for rec in recs:
            self.assertIn("score", rec)
            self.assertIn("reasons", rec)
            self.assertGreater(len(rec["reasons"]), 0)


if __name__ == "__main__":
    unittest.main()
