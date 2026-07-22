from engine.core.decision_engine import MoroccoDecisionEngine
from engine.agents.platform_recommender import PlatformRecommender
from engine.agents.competitor_monitor import CompetitorMonitor
from engine.agents.trend_monitor import TrendMonitor
from engine.core.market_intelligence_manager import MarketIntelligenceManager
from engine.ml.features import FeatureExtractor
from engine.ml.model import ProductSuccessModel
import pandas as pd


class FullAnalyzer:
    """
    The Master Intelligence Pipeline.
    Coordinates all agents to provide a 360-degree product analysis.
    All data sourced from the real SQLite database.
    """

    def __init__(self):
        self.manager = MarketIntelligenceManager()
        self.decision_engine = MoroccoDecisionEngine()
        self.platform_engine = PlatformRecommender(self.manager.data["platforms"])
        self.competitor_engine = CompetitorMonitor()
        self.trend_monitor = TrendMonitor()
        self.fe = FeatureExtractor(self.manager.data)
        self.ml_model = ProductSuccessModel()

    def run_360_analysis(self, product_name: str, category: str, price: float) -> dict:
        """
        Runs the complete 360° intelligence pipeline:
          1. Market fit via DecisionEngine (fuzzy category + DB demand)
          2. ML success prediction (features + live buzz injection)
          3. Platform recommendations (real DB scoring)
          4. Competitor landscape (silver_products table first)
        """
        # 1. Market Fit
        market_report = self.decision_engine.analyze_product(product_name, category, price, 0.8)

        # 2. ML Success Prediction with buzz injection
        buzz_score = self.trend_monitor.get_buzz_score(product_name)
        raw_df = pd.DataFrame([{
            "title": product_name,
            "price": price,
            "category": category,
            "rating": 4.5,
        }])
        features = self.fe.extract_features(raw_df).iloc[0].copy()

        # Blend real market demand with live buzz so predictions vary by product
        features["market_demand_index"] = min(
            1.0,
            features["market_demand_index"] * 0.7 + buzz_score * 0.3,
        )
        ml_probability = self.ml_model.predict(features)

        # 3. Platform Recommendations (uses DB reach + trust + category/price scoring)
        platforms = self.platform_engine.recommend(category, price)

        # 4. Competitor Landscape (silver_products first, seeds as fallback)
        competitors = self.competitor_engine.get_competitors(product_name)

        return {
            "summary": market_report,
            "ml_prediction": {
                "success_probability": round(ml_probability * 100, 1),
                "risk": self.ml_model.get_risk_assessment(ml_probability),
            },
            "platforms": platforms,
            "competitors": competitors,
        }
