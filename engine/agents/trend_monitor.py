from engine.db.database_manager import DatabaseManager
import random

class TrendMonitor:
    """
    Tracks social media and search trends in Morocco using SQL.
    """
    def __init__(self):
        self.db = DatabaseManager()

    def get_buzz_score(self, keyword):
        keyword = keyword.lower()
        
        # 1. Direct match from SQL
        res = self.db.fetch_one("SELECT buzz_score FROM trends WHERE keyword = ?", (keyword,))
        if res:
            return res['buzz_score']
        
        # 2. Partial match
        all_trends = self.db.fetch_all("SELECT keyword, buzz_score FROM trends")
        for row in all_trends:
            key = row['keyword']
            if key in keyword or keyword in key:
                return row['buzz_score'] * 0.8
        
        # 3. Baseline for unknown
        return random.uniform(0.1, 0.3)

    def get_top_trends(self, limit=5):
        return self.db.fetch_all(
            "SELECT keyword, buzz_score FROM trends ORDER BY buzz_score DESC LIMIT ?",
            (limit,)
        )

    def update_trend(self, keyword, buzz_score):
        """Upserts a trend into the database."""
        self.db.execute_query(
            "INSERT OR REPLACE INTO trends (keyword, buzz_score, last_updated) VALUES (?, ?, CURRENT_TIMESTAMP)",
            (keyword.lower(), buzz_score)
        )
