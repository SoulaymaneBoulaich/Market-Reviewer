import pandas as pd
import numpy as np


def _fuzzy_match_category(user_input: str, category_keys: list) -> str:
    """
    Maps free-text category input to the closest DB key.
    Mirrors the logic in decision_engine so ML demand always uses real data.
    """
    query = str(user_input).lower().strip()
    query_words = query.replace(" ", "_").replace("-", "_").split("_")

    # 1. Exact key match
    normalised = query.replace(" ", "_")
    if normalised in category_keys:
        return normalised

    # 2. All meaningful words appear in the key
    meaningful = [w for w in query_words if len(w) > 2]
    for key in category_keys:
        if meaningful and all(w in key for w in meaningful):
            return key

    # 3. Any meaningful word appears in the key
    for key in category_keys:
        if any(w in key for w in query_words if len(w) > 3):
            return key

    return None


class FeatureExtractor:
    """
    Transforms raw product data into ML-ready features for the Moroccan market.
    Uses fuzzy category matching so demand is always sourced from real DB data.
    """

    def __init__(self, market_data: dict):
        self.market_data = market_data
        self._category_keys = list(market_data.get("categories", {}).keys())

    def _get_demand(self, raw_category: str) -> float:
        """
        Resolves a free-text category string to its DB demand score.
        Returns 0.5 only as a last resort for genuinely unknown categories.
        """
        matched = _fuzzy_match_category(raw_category, self._category_keys)
        if matched:
            return self.market_data["categories"][matched].get("demand", 0.5)
        return 0.5

    def extract_features(self, product_df: pd.DataFrame) -> pd.DataFrame:
        if product_df.empty:
            return pd.DataFrame()

        features = pd.DataFrame()
        price_sensitivity = self.market_data["price_sensitivity"]

        # 1. Price features
        features["price_mad"] = product_df["price"]
        features["is_budget"] = (product_df["price"] <= price_sensitivity.get("budget", 500)).astype(int)
        features["is_premium"] = (product_df["price"] > price_sensitivity.get("mid_range", 2500)).astype(int)

        # 2. Market demand — uses real DB values via fuzzy match
        features["market_demand_index"] = product_df["category"].apply(self._get_demand)

        # 3. Text features
        features["title_length"] = product_df["title"].str.len()
        features["has_discount"] = (
            product_df["title"].str.contains(r"%|OFF|PROMO|SALE", case=False, regex=True).astype(int)
        )

        # 4. Rating / sentiment
        if "rating" in product_df.columns:
            features["rating_score"] = product_df["rating"].fillna(3.5)
        else:
            features["rating_score"] = 4.0

        return features
