from engine.core.decision_engine import MoroccoDecisionEngine
from engine.db.database_manager import DatabaseManager


class IntelligenceBridge:
    """
    Connects the Telegram bot to the MoroccoDecisionEngine.
    All market context is sourced directly from the SQLite database.
    """

    def __init__(self):
        self.engine = MoroccoDecisionEngine()
        self.db = DatabaseManager()

    def analyze(self, product_name: str, category: str, price_mad: float, ai_score: float = 0.8) -> dict:
        """Analyzes a product through the full intelligence pipeline."""
        return self.engine.analyze_product(
            product_name=product_name,
            category=category,
            price_mad=price_mad,
            ai_success_score=ai_score,
        )

    def get_market_context(self) -> dict:
        """
        Returns general market context for /market and conversation use.
        - Categories: real display_names from DB, sorted by demand DESC
        - Price sensitivity: live from market_config table
        - Hot items: top trending_items per top category
        """
        # 1. Categories sorted by demand (use gold demand if available)
        rows = self.db.fetch_all("""
            SELECT c.id, c.display_name,
                   COALESCE(g.demand_score, c.demand) AS effective_demand
            FROM categories c
            LEFT JOIN gold_market_trends g ON c.id = g.category_id
            ORDER BY effective_demand DESC
        """)
        category_display_names = [r["display_name"] for r in rows]

        # 2. Price sensitivity from market_config
        config = self.db.fetch_all("SELECT key, value FROM market_config WHERE key LIKE 'price_%'")
        price_sensitivity = {
            row["key"].replace("price_", ""): int(row["value"])
            for row in config
        }

        # 3. Top trending items across all categories
        hot_items = self.db.fetch_all("""
            SELECT ti.item_name, c.display_name AS category_name
            FROM trending_items ti
            JOIN categories c ON ti.category_id = c.id
            LIMIT 6
        """)

        return {
            "price_sensitivity": price_sensitivity,
            "popular_categories": category_display_names,
            "hot_items": hot_items,
        }
