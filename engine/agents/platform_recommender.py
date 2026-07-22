from engine.db.database_manager import DatabaseManager


# Strategies and scoring hints per platform — kept here because the DB
# only stores reach & trust_level, not Moroccan-specific selling tactics.
_PLATFORM_STRATEGIES = {
    "Jumia": {
        "strategy": "List with COD (Cash on Delivery) — required for mass market",
        "best_for_price_range": (0, 1500),
        "best_for_categories": ["home_kitchen_appliances", "smart_home", "beauty_skincare"],
        "base_score": 50,
    },
    "Avito": {
        "strategy": "Price negotiation via phone call — include WhatsApp number in listing",
        "best_for_price_range": (800, 999999),
        "best_for_categories": ["electronics_refurbished", "automotive_accessories"],
        "base_score": 40,
    },
    "Instagram": {
        "strategy": "Reels + Story ads — DM to WhatsApp COD flow converts best",
        "best_for_price_range": (0, 2000),
        "best_for_categories": ["fashion_streetwear", "beauty_skincare"],
        "base_score": 35,
    },
    "Facebook Marketplace": {
        "strategy": "Local community groups — always include delivery option",
        "best_for_price_range": (0, 3000),
        "best_for_categories": ["automotive_accessories", "home_kitchen_appliances"],
        "base_score": 25,
    },
}


class PlatformRecommender:
    """
    Scores and ranks Moroccan selling platforms for a product.
    Uses real platform data from the DB combined with category/price heuristics.
    """

    def __init__(self, platform_data: dict):
        # platform_data comes from MarketIntelligenceManager (sourced from DB)
        self.db_platforms = platform_data
        self.db = DatabaseManager()

    def recommend(self, category: str, price: float, target_audience: str = "General") -> list:
        """
        Returns the top 2 recommended platforms with scores and strategies.
        """
        scored = []

        for name, db_info in self.db_platforms.items():
            hints = _PLATFORM_STRATEGIES.get(name, {})
            score = hints.get("base_score", 20)

            # Bonus: reach
            if db_info.get("reach") == "National":
                score += 20

            # Bonus: trust level
            if "High" in db_info.get("trust_level", ""):
                score += 15
            elif "Medium" in db_info.get("trust_level", ""):
                score += 8

            # Bonus: price range fit
            low, high = hints.get("best_for_price_range", (0, 999999))
            if low <= price <= high:
                score += 25

            # Bonus: category fit
            best_cats = hints.get("best_for_categories", [])
            cat_lower = category.lower().replace(" ", "_")
            if any(c in cat_lower or cat_lower in c for c in best_cats):
                score += 20

            strategy = hints.get("strategy", "COD (Cash on Delivery)")
            scored.append({
                "platform": name,
                "score": score,
                "strategy": strategy,
                "reach": db_info.get("reach", "Unknown"),
            })

        scored.sort(key=lambda x: x["score"], reverse=True)
        return scored[:2]
