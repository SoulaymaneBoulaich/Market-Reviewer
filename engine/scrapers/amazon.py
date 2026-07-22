from engine.Scrapers.base_scraper import BaseScraper
from bs4 import BeautifulSoup
import pandas as pd
import os

class AmazonScraper(BaseScraper):
    def extract_product_data(self, html):
        s = BeautifulSoup(html, "html.parser")
        products = []

        # BROAD SELECTOR: Amazon uses several container types for search results
        # This catches the most common ones
        items = s.find_all("div", {"data-component-type": "s-search-result"})

        for item in items:
            title = item.select_one("h2 span")
            # Grab both whole and fraction for a clean float later
            price_whole = item.select_one(".a-price-whole")
            price_fraction = item.select_one(".a-price-fraction")
            rating = item.select_one(".a-icon-alt")

            if title and price_whole:
                # Combine whole + fraction (e.g., 21843 + 90 = 21843.90)
                fraction = price_fraction.text.strip() if price_fraction else "00"
                # Remove non-numeric chars from whole part (like commas or dots)
                clean_whole = price_whole.text.strip().replace(',', '').replace('.', '')
                full_price = f"{clean_whole}.{fraction}"
                
                products.append({
                    "title": title.text.strip(),
                    "price": full_price,
                    "rating": rating.text.strip() if rating else "N/A",
                    "source": "Amazon"
                })

        return products 
    
    def scrape_multiple_products(self, keywords):
        """Iterates through a list of keywords and aggregates data."""
        all_data = []
        for word in keywords:
            search_url = f"https://www.amazon.com/s?k={word.replace(' ', '+')}"
            print(f"Crawling Amazon for: {word}")

            # Pass the Amazon-specific selector to wait for results
            html = self.scrape_page(search_url, results_selector="div[data-component-type='s-search-result']")
            
            # --- DEBUG: CHECK FOR BLOCKS ---
            if "api-services-support@amazon.com" in html or "robot check" in html.lower():
                print(f"ALERT: Amazon BLOCKED the request for '{word}'. Try again later or update headers.")
                continue

            product_list = self.extract_product_data(html)
            print(f"Extracted {len(product_list)} products for '{word}'")

            for prod in product_list:
                prod['category_search'] = word
            
            all_data.extend(product_list)
            self.human_delay()
            
        return all_data

if __name__ == "__main__":
    scraper = AmazonScraper()
    
    product_categories = [
        "electronics", 
        "laptops computers", 
        "smart home",
        "automotive electronics"
    ]

    data = scraper.scrape_multiple_products(product_categories)

    # If data is empty, we print a warning so you know why the file wasn't created
    if not data:
        print("No data collected across all categories. Check your internet or if Amazon is blocking you.")
    else:
        # --- DYNAMIC PATH LOGIC ---
        # Fixed: Ensuring we point to the project root 'data' folder
        current_file_path = os.path.abspath(__file__) # engine/Scrapers/amazon.py
        project_root = os.path.dirname(os.path.dirname(os.path.dirname(current_file_path)))
        file_path = os.path.join(project_root, "data", "bronze", "amazon_test.csv")
        
        df = pd.DataFrame(data)

        if os.path.exists(file_path):
            existing_df = pd.read_csv(file_path)
            combined_df = pd.concat([existing_df, df], ignore_index=True)
            
            # Drop duplicates based on Title to keep Bronze layer clean
            combined_df.drop_duplicates(subset=['title'], keep='first', inplace=True)
            
            combined_df.to_csv(file_path, index=False)
            print(f"Appended to {file_path}. Total items: {len(combined_df)}")
        else:
            # Create directory if missing
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            df.to_csv(file_path, index=False)
            print(f"Created new Bronze file at {file_path}")