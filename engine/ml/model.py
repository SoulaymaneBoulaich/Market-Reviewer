import numpy as np

class ProductSuccessModel:
    """
    A simulated XGBoost/RandomForest model tailored for Moroccan E-commerce.
    In production, this would be a loaded .pkl or .onnx model.
    """
    def __init__(self):
        # Simulated weights learned from historical Jumia/Avito data
        self.weights = {
            "market_demand_index": 0.4,
            "price_accessibility": 0.3,
            "rating_score": 0.2,
            "has_discount": 0.1
        }

    def predict(self, feature_row):
        """
        Input: A dictionary or Series of features.
        Output: Probability of success (0.0 to 1.0).
        """
        # Linear combination (Simulating a decision tree/ensemble output)
        score = (
            feature_row['market_demand_index'] * self.weights['market_demand_index'] +
            (1 - feature_row['is_premium'] * 0.5) * self.weights['price_accessibility'] + # Penalize very premium
            (feature_row['rating_score'] / 5.0) * self.weights['rating_score'] +
            feature_row['has_discount'] * self.weights['has_discount']
        )
        
        # Add some non-linearity (Sigmoid-like)
        probability = 1 / (1 + np.exp(-10 * (score - 0.5)))
        
        return probability

    def get_risk_assessment(self, probability):
        if probability > 0.8: return "VERY LOW RISK"
        if probability > 0.6: return "LOW RISK"
        if probability > 0.4: return "MODERATE RISK"
        return "HIGH RISK"
