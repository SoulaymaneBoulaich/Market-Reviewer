import sqlite3
import json
import os

class DatabaseManager:
    """
    Main SQL Database Manager for the Product Intelligence Suite.
    Uses SQLite for a robust, queryable data layer.
    """
    def __init__(self, db_path="data/market_intelligence.db"):
        self.db_path = db_path
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row
        self._create_tables()

    def _create_tables(self):
        cursor = self.conn.cursor()
        
        # 1. Market Config (Global settings)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS market_config (
                key TEXT PRIMARY KEY,
                value TEXT
            )
        ''')

        # 2. Categories Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS categories (
                id TEXT PRIMARY KEY,
                display_name TEXT NOT NULL,
                demand REAL,
                competition REAL,
                notes TEXT
            )
        ''')
        
        # 3. Trending Items
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS trending_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category_id TEXT,
                item_name TEXT,
                FOREIGN KEY (category_id) REFERENCES categories (id)
            )
        ''')
        
        # 4. Watchlists Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS watchlists (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL,
                product_name TEXT NOT NULL,
                category TEXT,
                price REAL,
                added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # 5. Platforms Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS platforms (
                id TEXT PRIMARY KEY,
                reach TEXT,
                trust_level TEXT
            )
        ''')

        # --- MEDALLION LAYERS ---

        # 6. BRONZE: Raw Data (Raw Scraper Output)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS bronze_raw_products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                source TEXT NOT NULL,
                raw_payload TEXT NOT NULL,
                scraped_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # 7. SILVER: Cleaned & Normalized Data
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS silver_products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                price_mad REAL,
                category TEXT,
                platform TEXT,
                condition TEXT,
                normalized_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # 8. GOLD: Curated Intelligence & Aggregates
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS gold_market_trends (
                category_id TEXT PRIMARY KEY,
                avg_price REAL,
                demand_score REAL,
                competition_score REAL,
                last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # 9. Trends Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS trends (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                keyword TEXT UNIQUE NOT NULL,
                buzz_score REAL DEFAULT 0.5,
                last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # 10. Intelligence Logs
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS intelligence_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_name TEXT,
                category TEXT,
                confidence_score REAL,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        self.conn.commit()

    def migrate_from_json(self, market_json_path, watchlist_json_path):
        """
        Migrates existing data from JSON files into the SQL database.
        """
        cursor = self.conn.cursor()
        
        # Migrate Market Data
        if os.path.exists(market_json_path):
            with open(market_json_path, 'r') as f:
                market_data = json.load(f)
                
            # Market Config (Price Sensitivity)
            for key, val in market_data['price_sensitivity'].items():
                cursor.execute('INSERT OR REPLACE INTO market_config (key, value) VALUES (?, ?)', (f"price_{key}", str(val)))

            # Categories
            for cat_id, info in market_data['categories'].items():
                cursor.execute('''
                    INSERT OR REPLACE INTO categories 
                    (id, display_name, demand, competition, notes)
                    VALUES (?, ?, ?, ?, ?)
                ''', (
                    cat_id, info['display_name'], info['demand'],
                    info['competition'], info['notes']
                ))
                
                # Trending Items
                cursor.execute('DELETE FROM trending_items WHERE category_id = ?', (cat_id,))
                for item in info['trending_items']:
                    cursor.execute('INSERT INTO trending_items (category_id, item_name) VALUES (?, ?)', (cat_id, item))

            # Platforms
            for p_id, info in market_data['platforms'].items():
                cursor.execute('INSERT OR REPLACE INTO platforms (id, reach, trust_level) VALUES (?, ?, ?)', (p_id, info['reach'], info['trust_level']))

        # Migrate Watchlists
        if os.path.exists(watchlist_json_path):
            with open(watchlist_json_path, 'r') as f:
                watch_data = json.load(f)
            
            for user_id, items in watch_data.items():
                for item in items:
                    cursor.execute('''
                        INSERT INTO watchlists (user_id, product_name, category, price)
                        VALUES (?, ?, ?, ?)
                    ''', (user_id, item['product'], item['category'], item['price']))

        self.conn.commit()
        print("Migration to SQL completed successfully!")

    def execute_query(self, query, params=()):
        cursor = self.conn.cursor()
        cursor.execute(query, params)
        self.conn.commit()
        return cursor

    def fetch_all(self, query, params=()):
        cursor = self.conn.cursor()
        cursor.execute(query, params)
        return [dict(row) for row in cursor.fetchall()]

    def fetch_one(self, query, params=()):
        cursor = self.conn.cursor()
        cursor.execute(query, params)
        row = cursor.fetchone()
        return dict(row) if row else None
