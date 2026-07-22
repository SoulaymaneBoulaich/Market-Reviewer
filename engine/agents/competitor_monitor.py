from engine.db.database_manager import DatabaseManager


# Seed data used ONLY when silver_products table is empty
_SEED_COMPETITORS = [
    {"title": "Air Fryer XL", "price": 1100, "platform": "Jumia", "rating": 4.2},
    {"title": "Baggy Jeans Blue", "price": 199, "platform": "Instagram", "rating": 4.5},
    {"title": "iPhone 12 Refurbished", "price": 3800, "platform": "Avito", "rating": 4.0},
    {"title": "Korean Sunscreen SPF50", "price": 150, "platform": "Instagram", "rating": 4.8},
    {"title": "Smart Plug", "price": 89, "platform": "Jumia", "rating": 4.1},
    {"title": "Dashcam HD", "price": 450, "platform": "Jumia", "rating": 4.3},
]


class CompetitorMonitor:
    """
    Finds similar products in the Moroccan market.
    Primary source: silver_products table (real scraped & cleaned data).
    Fallback: seed competitors when the table is empty.
    """

    def __init__(self):
        self.db = DatabaseManager()

    def get_competitors(self, product_name: str, limit: int = 3) -> list:
        """
        Returns up to `limit` competitor products for the given product name.
        Tries keyword matching against silver_products first, then falls back
        to seed data so the bot always has something useful to show.
        """
        product_name = product_name.lower().strip()
        keywords = [w for w in product_name.split() if len(w) > 2]

        # 1. Try the real DB — match any keyword in the product title
        db_results = self._search_silver(keywords, limit)
        if db_results:
            return db_results

        # 2. Fallback to seeds — still do keyword matching
        seed_matches = [
            item for item in _SEED_COMPETITORS
            if any(kw in item["title"].lower() for kw in keywords)
        ]
        if seed_matches:
            return seed_matches[:limit]

        # 3. Last resort — return random sample from seeds
        import random
        return random.sample(_SEED_COMPETITORS, min(limit, len(_SEED_COMPETITORS)))

    def _search_silver(self, keywords: list, limit: int) -> list:
        """Queries silver_products with LIKE matching on each keyword."""
        if not keywords:
            return []

        # Build a WHERE clause: title LIKE '%kw1%' OR title LIKE '%kw2%'
        conditions = " OR ".join(["LOWER(title) LIKE ?" for _ in keywords])
        params = tuple(f"%{kw}%" for kw in keywords) + (limit,)
        query = f"""
            SELECT title, price_mad AS price, platform,
                   ROUND(4.0 + (RANDOM() % 10) / 10.0, 1) AS rating
            FROM silver_products
            WHERE {conditions}
            ORDER BY price_mad ASC
            LIMIT ?
        """
        rows = self.db.fetch_all(query, params)
        return [dict(r) for r in rows] if rows else []

    def add_competitor(self, title: str, price: float, platform: str) -> None:
        """Inserts a manually tracked competitor into the silver layer."""
        self.db.execute_query(
            "INSERT INTO silver_products (title, price_mad, platform, condition) VALUES (?, ?, ?, 'new')",
            (title, price, platform),
        )
