import json
from engine.db.database_manager import DatabaseManager

class MedallionProcessor:
    """
    Handles data movement between Bronze, Silver, and Gold layers.
    """
    def __init__(self):
        self.db = DatabaseManager()

    def ingest_to_bronze(self, source, raw_data):
        """Saves raw scraper output."""
        query = "INSERT INTO bronze_raw_products (source, raw_payload) VALUES (?, ?)"
        self.db.execute_query(query, (source, json.dumps(raw_data)))

    def bronze_to_silver(self):
        """Cleans and normalizes data from Bronze to Silver."""
        raw_items = self.db.fetch_all("SELECT * FROM bronze_raw_products")
        processed_count = 0
        
        for item in raw_items:
            payload = json.loads(item['raw_payload'])
            
            # Basic Cleaning Logic
            title = payload.get('title', 'Unknown').strip()
            price = float(payload.get('price', 0))
            platform = item['source']
            category = payload.get('category', 'general')
            
            # Deduplication check (simple by title/price/platform)
            exists = self.db.fetch_one(
                "SELECT id FROM silver_products WHERE title = ? AND price_mad = ? AND platform = ?",
                (title, price, platform)
            )
            
            if not exists:
                self.db.execute_query(
                    "INSERT INTO silver_products (title, price_mad, category, platform) VALUES (?, ?, ?, ?)",
                    (title, price, category, platform)
                )
                processed_count += 1
                
        return processed_count

    def silver_to_gold(self):
        """Aggregates data from Silver to Gold for intelligence."""
        # Calculate averages and demand by category
        # Using a count-based demand score normalized by a target volume (e.g., 50 items = 1.0 demand)
        query = '''
            INSERT OR REPLACE INTO gold_market_trends (category_id, avg_price, demand_score, competition_score, last_updated)
            SELECT 
                category, 
                AVG(price_mad) as avg_price,
                MIN(COUNT(*) / 50.0, 1.0) as demand_score, 
                (SELECT competition FROM categories WHERE id = silver_products.category) as competition_score,
                CURRENT_TIMESTAMP
            FROM silver_products
            GROUP BY category
        '''
        self.db.execute_query(query)
        return True

    def gold_to_intelligence(self):
        """Syncs the latest Gold intelligence back to the Categories table."""
        trends = self.db.fetch_all("SELECT * FROM gold_market_trends")
        for trend in trends:
            self.db.execute_query(
                "UPDATE categories SET demand = ?, notes = ? WHERE id = ?",
                (trend['demand_score'], f"Updated via Gold layer on {trend['last_updated']}", trend['category_id'])
            )
        return len(trends)
