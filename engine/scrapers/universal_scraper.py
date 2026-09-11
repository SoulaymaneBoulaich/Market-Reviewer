import asyncio
import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from playwright.async_api import async_playwright
import random
from engine.core.medallion_processor import MedallionProcessor

class UniversalScraper:
    """
    Advanced Playwright-based scraper with stealth and Medallion integration.
    """
    def __init__(self):
        self.processor = MedallionProcessor()
        self.user_agents = [
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36",
            "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36"
        ]

    async def scrape_site(self, site_name, url, selectors):
        """
        Generic scraping logic for any site.
        selectors = {'container': '...', 'title': '...', 'price': '...'}
        """
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            context = await browser.new_context(user_agent=random.choice(self.user_agents))
            page = await context.new_page()
            
            print(f"Scraping {site_name}: {url}")
            try:
                await page.goto(url, wait_until="domcontentloaded", timeout=20000)
                await asyncio.sleep(2) # Give dynamic items a moment to render
                
                # Wait for products to load
                try:
                    await page.wait_for_selector(selectors['container'], timeout=8000)
                except Exception:
                    print(f"[{site_name}] Container selector wait timed out, attempting direct extraction...")
                
                products = await page.query_selector_all(selectors['container'])
                results = []
                
                for product in products[:20]: # Top 20 items
                    title_el = await product.query_selector(selectors['title'])
                    price_el = await product.query_selector(selectors['price'])
                    
                    if title_el and price_el:
                        title = await title_el.inner_text()
                        price_raw = await price_el.inner_text()
                        
                        # Clean price (e.g. "1.200 MAD" -> 1200)
                        price_clean = "".join(filter(str.isdigit, price_raw))
                        
                        raw_payload = {
                            "title": title.strip(),
                            "price": price_clean,
                            "url": page.url,
                            "category": "auto_detected"
                        }
                        
                        # Ingest directly to Bronze
                        self.processor.ingest_to_bronze(site_name, raw_payload)
                        results.append(raw_payload)
                
                print(f"Successfully scraped {len(results)} items from {site_name}")
                return results
                
            except Exception as e:
                print(f"Notice during {site_name} scraping: {e}")
                return []
            finally:
                await browser.close()
