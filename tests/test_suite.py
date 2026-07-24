import unittest
import sys
import pandas as pd
from pathlib import Path

# Add project root to path
sys.path.append(str(Path(__file__).resolve().parents[1]))

from engine.core.decision_engine import MoroccoDecisionEngine
from engine.ml.features import FeatureExtractor
from engine.ml.model import ProductSuccessModel
from telegram_bot.utils.formatter import escape_markdown, format_report


class TestMarketReviewerEngine(unittest.TestCase):

    def setUp(self):
        self.decision_engine = MoroccoDecisionEngine()
        sample_market_data = {
            "categories": {
                "home_kitchen": {"demand": 0.85},
                "electronics": {"demand": 0.90}
            },
            "price_sensitivity": {
                "budget": 500,
                "mid_range": 2500
            }
        }
        self.feature_extractor = FeatureExtractor(sample_market_data)
        self.success_model = ProductSuccessModel()

    def test_decision_engine_analysis(self):
        result = self.decision_engine.analyze_product(
            product_name="Air Fryer", category="home kitchen", price_mad=1200, ai_success_score=0.85
        )
        self.assertIsNotNone(result)
        self.assertIn("decision", result)
        self.assertIn("confidence", result)
        self.assertIn("strategy", result)
        self.assertIn(result["decision"], ["GO", "NO-GO"])

    def test_feature_extractor(self):
        df = pd.DataFrame([{
            "title": "Wireless Earbuds PROMO",
            "price": 350,
            "category": "electronics",
            "rating": 4.5
        }])
        features = self.feature_extractor.extract_features(df)
        self.assertIn("market_demand_index", features.columns)
        self.assertIn("is_premium", features.columns)
        self.assertEqual(features["market_demand_index"].iloc[0], 0.90)

    def test_product_success_model(self):
        feature_row = {
            "market_demand_index": 0.8,
            "is_premium": 0,
            "rating_score": 4.5,
            "has_discount": 1,
        }
        prob = self.success_model.predict(feature_row)
        risk = self.success_model.get_risk_assessment(prob)
        self.assertTrue(0.0 <= prob <= 1.0)
        self.assertIn(risk, ["VERY LOW RISK", "LOW RISK", "MODERATE RISK", "HIGH RISK"])

    def test_escape_markdown(self):
        escaped = escape_markdown("Air_Fryer! [1200]")
        self.assertIn(r"\_", escaped)
        self.assertIn(r"\[", escaped)

    def test_format_report(self):
        report = {
            "product": "Air Fryer",
            "decision": "GO",
            "confidence": 85.0,
            "strategy": {
                "target_price_mad": 1200,
                "best_channel": "Jumia",
                "suggested_alternatives": ["Avito", "Facebook Marketplace"]
            }
        }
        formatted = format_report(report)
        self.assertIn("Intelligence Report", formatted)
        self.assertIn("Air Fryer", formatted)
        self.assertIn("Jumia", formatted)


if __name__ == "__main__":
    unittest.main()
