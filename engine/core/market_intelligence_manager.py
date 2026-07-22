from engine.db.database_manager import DatabaseManager
import json
class MarketIntelligenceManager:
    """
    Manages the intelligence data for the Moroccan market using SQL.
    """
    def __init__(self):
        self.db = DatabaseManager()
        self._load_data()

    def _load_data(self):
        """Reconstructs the internal dictionary structure from SQL for backward compatibility."""
        # 1. Price Sensitivity
        config = self.db.fetch_all("SELECT * FROM market_config WHERE key LIKE 'price_%'")
        price_sensitivity = {}
        for row in config:
            key = row['key'].replace("price_", "")
            price_sensitivity[key] = int(row['value'])
        
        # 2. Categories + Gold Intelligence
        query = '''
            SELECT c.*, g.avg_price, g.demand_score as live_demand
            FROM categories c
            LEFT JOIN gold_market_trends g ON c.id = g.category_id
        '''
        categories_rows = self.db.fetch_all(query)
        categories = {}
        for row in categories_rows:
            cat_id = row['id']
            trending = self.db.fetch_all("SELECT item_name FROM trending_items WHERE category_id = ?", (cat_id,))
            
            # Use Gold demand if available, otherwise fallback to static demand
            final_demand = row['live_demand'] if row['live_demand'] else row['demand']
            
            categories[cat_id] = {
                "display_name": row['display_name'],
                "demand": round(final_demand, 2),
                "competition": row['competition'],
                "notes": row['notes'],
                "avg_market_price": row['avg_price'],
                "trending_items": [t['item_name'] for t in trending],
                "best_platforms": ["Jumia", "Instagram"]
            }
            
        # 3. Platforms
        platforms_rows = self.db.fetch_all("SELECT * FROM platforms")
        platforms = {row['id']: {"reach": row['reach'], "trust_level": row['trust_level']} for row in platforms_rows}
        
        self.data = {
            "price_sensitivity": price_sensitivity,
            "categories": categories,
            "platforms": platforms
        }

    def get_category(self, category_id):
        return self.data["categories"].get(category_id)

    def get_all_categories(self):
        return list(self.data["categories"].keys())

    def get_price_sensitivity(self):
        return self.data["price_sensitivity"]

    def get_platform_info(self, platform_name):
        return self.data["platforms"].get(platform_name, {})

    def update_category(self, category_id, demand=None, competition=None, notes=None):
        """Updates a category's metrics in the SQL database."""
        updates = []
        params = []
        if demand is not None:
            updates.append("demand = ?")
            params.append(demand)
        if competition is not None:
            updates.append("competition = ?")
            params.append(competition)
        if notes is not None:
            updates.append("notes = ?")
            params.append(notes)
            
        if not updates:
            return
            
        params.append(category_id)
        query = f"UPDATE categories SET {', '.join(updates)} WHERE id = ?"
        self.db.execute_query(query, tuple(params))
        self._load_data() # Refresh cache

    def set_price_sensitivity(self, key, value):
        """Updates a price sensitivity config in SQL."""
        self.db.execute_query(
            "INSERT OR REPLACE INTO market_config (key, value) VALUES (?, ?)",
            (f"price_{key}", str(value))
        )
        self._load_data() # Refresh cache
