from engine.core.market_intelligence_manager import MarketIntelligenceManager
from engine.agents.trend_monitor import TrendMonitor
from engine.core.market_analyzer import WEIGHTS
from engine.db.database_manager import DatabaseManager


def _fuzzy_match_category(user_input: str, category_keys: list) -> str:
    """
    Maps free-text user input (e.g. 'home kitchen', 'beauty', 'fashion')
    to the closest DB category key (e.g. 'home_kitchen_appliances').
    Strategy:
      1. Exact key match
      2. All words of user_input appear in category key
      3. Any word of user_input appears in category key
      4. Fallback: return None (caller uses neutral defaults)
    """
    query = user_input.lower().strip()
    query_words = query.replace(" ", "_").replace("-", "_").split("_")

    # 1. Exact match
    if query.replace(" ", "_") in category_keys:
        return query.replace(" ", "_")

    # 2. All words present in key
    for key in category_keys:
        if all(w in key for w in query_words if len(w) > 2):
            return key

    # 3. Any meaningful word present in key
    for key in category_keys:
        if any(w in key for w in query_words if len(w) > 3):
            return key

    return None


class MoroccoDecisionEngine:
    def __init__(self):
        self.manager = MarketIntelligenceManager()
        self.trend_monitor = TrendMonitor()
        self.db = DatabaseManager()
        self.category_intelligence = self.manager.data["categories"]
        self.price_sensitivity = self.manager.data["price_sensitivity"]
        self.platform_profiles = self.manager.data["platforms"]
        self.weights = {
            **WEIGHTS,
            "trend_buzz": 0.15,
            "market_demand": 0.35,
        }

    def _resolve_category(self, user_input: str) -> tuple:
        """
        Returns (matched_key, cat_data) using fuzzy matching.
        Falls back to neutral defaults if no match found.
        """
        keys = list(self.category_intelligence.keys())
        matched_key = _fuzzy_match_category(user_input, keys)

        if matched_key and matched_key in self.category_intelligence:
            cat_data = self.category_intelligence[matched_key]
            return matched_key, cat_data

        # Neutral defaults when category is unrecognised
        return None, {
            "demand": 0.5,
            "competition": 0.5,
            "best_platforms": ["Jumia"],
            "trending_items": [],
            "display_name": user_input.title(),
        }

    def _calculate_price_fit(self, price_mad: float) -> float:
        """Scores how well the price fits the Moroccan mass market."""
        ps = self.price_sensitivity
        if price_mad <= ps.get("budget", 500):
            return 0.9
        elif price_mad <= ps.get("mid_range", 2500):
            return 0.6
        elif price_mad <= ps.get("premium", 8000):
            return 0.3
        else:
            return 0.1

    def _get_suggested_alternatives(self, matched_key: str, cat_data: dict) -> list:
        """
        Pulls trending_items from the DB for the matched category.
        Falls back to the category display name if empty.
        """
        if matched_key:
            rows = self.db.fetch_all(
                "SELECT item_name FROM trending_items WHERE category_id = ? LIMIT 4",
                (matched_key,)
            )
            if rows:
                return [r["item_name"] for r in rows]

        display = cat_data.get("display_name", "General merchandise")
        return [f"Other {display} products"]

    def analyze_product(self, product_name: str, category: str, price_mad: float, ai_success_score: float):
        """
        The main intelligence pipeline for a single product.
        All data is sourced from the SQLite database.
        """
        print(f"\n[bold cyan]Analyzing Market Fit for: {product_name}[/bold cyan]")

        # 1. Resolve category from DB using fuzzy match
        matched_key, cat_data = self._resolve_category(category)

        # 2. Calculate sub-scores
        price_fit = self._calculate_price_fit(price_mad)
        demand = cat_data["demand"]
        buzz_score = self.trend_monitor.get_buzz_score(product_name)

        # 3. Final confidence score
        confidence_score = (
            (ai_success_score * self.weights["ai_product_quality"]) +
            (demand * self.weights["market_demand"]) +
            (price_fit * self.weights["price_fit"]) +
            (buzz_score * self.weights["trend_buzz"])
        )

        # 4. Recommendation
        recommendation = "GO" if confidence_score >= 0.65 else "NO-GO"

        # 5. Primary platform — read from DB data
        best_platforms = cat_data.get("best_platforms", ["Jumia"])
        primary = best_platforms[0] if best_platforms else "Jumia"
        platform_info = self.platform_profiles.get(primary, {})
        if price_mad > self.price_sensitivity.get("premium", 8000):
            best_channel = "Avito (Moroccans prefer negotiation for high-ticket items)"
        else:
            trust = platform_info.get("trust_level", "Standard")
            best_channel = f"{primary} — {trust}"

        # 6. Alternatives from trending_items in DB
        alternatives = self._get_suggested_alternatives(matched_key, cat_data)

        report = {
            "product": product_name,
            "decision": recommendation,
            "confidence": round(confidence_score * 100, 1),
            "category_matched": matched_key or category,
            "metrics": {
                "ai_quality_score": round(ai_success_score, 2),
                "morocco_demand": demand,
                "price_accessibility": price_fit,
                "trend_buzz": round(buzz_score, 2),
            },
            "strategy": {
                "target_price_mad": price_mad,
                "best_channel": best_channel,
                "suggested_alternatives": alternatives,
            },
        }

        return report