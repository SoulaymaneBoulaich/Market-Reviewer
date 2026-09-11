import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from engine.db.database_manager import DatabaseManager
from engine.agents.trend_monitor import TrendMonitor

def run_migration():
    db = DatabaseManager()
    market_json = "data/intelligence/market_data.json"
    watchlist_json = "data/users/watchlists.json"
    
    print("Starting migration from JSON to SQLite...")
    db.migrate_from_json(market_json, watchlist_json)
    
    print("Seeding initial trends...")
    tm = TrendMonitor()
    initial_trends = {
        "air fryer": 0.92,
        "baggy jeans": 0.88,
        "cargo pants": 0.85,
        "korean skincare": 0.95,
        "iphone refurbished": 0.82,
        "smartwatch ultra": 0.78,
        "yoga mat": 0.65
    }
    for keyword, score in initial_trends.items():
        tm.update_trend(keyword, score)
        
    print("Migration and seeding finished.")

if __name__ == "__main__":
    run_migration()
