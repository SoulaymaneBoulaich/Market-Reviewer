from engine.db.database_manager import DatabaseManager

class WatchlistManager:
    """
    Manages user product watchlists and persistent tracking using SQL.
    """
    def __init__(self):
        self.db = DatabaseManager()

    def add_to_watchlist(self, user_id, product_name, category, price):
        query = '''
            INSERT INTO watchlists (user_id, product_name, category, price)
            VALUES (?, ?, ?, ?)
        '''
        self.db.execute_query(query, (str(user_id), product_name, category, price))
        return True

    def get_watchlist(self, user_id):
        query = "SELECT * FROM watchlists WHERE user_id = ? ORDER BY added_at DESC"
        return self.db.fetch_all(query, (str(user_id),))
