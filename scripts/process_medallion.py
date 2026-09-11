import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from engine.core.medallion_processor import MedallionProcessor

def seed_and_process():
    mp = MedallionProcessor()
    
    print("1. Seeding Bronze Layer with raw scraper data...")
    raw_samples = [
        {"title": "Air Fryer 5L", "price": 1250, "category": "home_kitchen_appliances"},
        {"title": "Air Fryer XXL", "price": 1400, "category": "home_kitchen_appliances"},
        {"title": "Baggy Jeans Black", "price": 250, "category": "fashion_streetwear"},
        {"title": "Baggy Jeans Blue", "price": 280, "category": "fashion_streetwear"}
    ]
    
    for item in raw_samples:
        mp.ingest_to_bronze("Jumia_Scraper", item)
        
    print("2. Processing Bronze -> Silver (Cleaning & Deduplication)...")
    count = mp.bronze_to_silver()
    print(f"   Processed {count} new clean items into Silver.")
    
    print("3. Processing Silver -> Gold (Aggregating Intelligence)...")
    mp.silver_to_gold()
    print("   Gold Trends updated!")

if __name__ == "__main__":
    seed_and_process()
