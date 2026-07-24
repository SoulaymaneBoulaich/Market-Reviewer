"""
Category Intelligence Module.
Provides taxonomy lookup, category demand index resolution, and price threshold analysis.
"""

from typing import Dict, Any, Optional


class CategoryIntelligence:
    """
    Manages category-specific intelligence metrics and taxonomy matching.
    """
    def __init__(self, category_data: Optional[Dict[str, Any]] = None):
        self.category_data = category_data or {}

    def get_category_demand(self, category_key: str) -> float:
        """Returns the demand index (0.0 to 1.0) for a given category key."""
        category_info = self.category_data.get(category_key, {})
        return category_info.get("demand", 0.5)

    def get_recommended_platforms(self, category_key: str) -> list:
        """Returns recommended distribution channels for a given category."""
        category_info = self.category_data.get(category_key, {})
        return category_info.get("best_platforms", ["Jumia"])
