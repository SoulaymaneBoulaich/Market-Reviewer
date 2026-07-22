import asyncio
import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from engine.scrapers.universal_scraper import UniversalScraper

async def run_market_scan():
    scraper = UniversalScraper()
    
    # 1. Jumia Morocco (Top 20 Smartphones)
    jumia_config = {
        "site_name": "Jumia_MA",
        "url": "https://www.jumia.ma/smartphones/",
        "selectors": {
            "container": "article.prd._fb",
            "title": "h3.name",
            "price": "div.prc"
        }
    }
    
    # 2. Avito Morocco (Top 20 Laptops)
    # Note: Avito has strict anti-bot, so we use common selectors
    avito_config = {
        "site_name": "Avito_MA",
        "url": "https://www.avito.ma/fr/maroc/ordinateurs_portables",
        "selectors": {
            "container": "div[data-testid='listing-card']",
            "title": "span[data-testid='listing-card-title']",
            "price": "span[data-testid='listing-card-price']"
        }
    }

    print("Starting Top 20 Market Scan...")
    
    # Run in parallel
    await asyncio.gather(
        scraper.scrape_site(**jumia_config),
        # scraper.scrape_site(**avito_config) # Enable when needed
    )
    
    print("\nMarket Scan Complete. Data is now in the Bronze layer.")
    print("Next Step: Run 'python scripts/process_medallion.py' to move data to Gold.")

if __name__ == "__main__":
    asyncio.run(run_market_scan())
