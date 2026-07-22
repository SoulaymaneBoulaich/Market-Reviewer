import pandas as pd
from engine.ml.features import FeatureExtractor
from engine.ml.model import ProductSuccessModel
from engine.core.market_intelligence_manager import MarketIntelligenceManager
from engine.agents.trend_monitor import TrendMonitor


class ProductPredictor:
    def __init__(self):
        self.manager = MarketIntelligenceManager()
        self.fe = FeatureExtractor(self.manager.data)
        self.model = ProductSuccessModel()
        self.trend_monitor = TrendMonitor()

    async def predict_success(self, product_name, category, target_price):
        """
        Uses the ML layer (Features + Model + Trend Buzz) for prediction.
        Buzz score is fetched live per product — unknown products get a random
        baseline, so results vary meaningfully across different inputs.
        """
        # 1. Live trend buzz for this specific product
        buzz_score = self.trend_monitor.get_buzz_score(product_name)

        # 2. Build a raw product dataframe
        raw_data = pd.DataFrame([{
            "title": product_name,
            "price": target_price,
            "category": category,
            "rating": 4.5
        }])

        # 3. Extract base features
        features = self.fe.extract_features(raw_data).iloc[0].copy()

        # 4. Inject buzz_score as an additional feature so results vary by product
        features['market_demand_index'] = min(
            1.0,
            features['market_demand_index'] * 0.7 + buzz_score * 0.3
        )

        # 5. Run ML prediction
        probability = self.model.predict(features)
        risk = self.model.get_risk_assessment(probability)

        return {
            "probability": probability * 100,
            "risk_level": risk,
            "prediction": "SUCCESS" if probability > 0.6 else "NEEDS WORK",
            "buzz_score": buzz_score,
        }
