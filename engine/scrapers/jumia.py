
import os
import pandas as pd
from datetime import datetime
from engine.Scrapers.base_scraper import BaseScraper
from bs4 import BeautifulSoup

class JumiaScraper(BaseScraper):
    def extract_products_data(self, html):
        soup = BeautifulSoup(html, "html.parser")
        prods = []

        if soup.select_one(".title.-pbm"):
            if "0 produits trouvés" in soup.select_one(".title.-pbm").text:
                return []

        items = soup.find_all("article", class_="prd")

        for item in items:
            title = item.select_one(".name")
            price = item.select_one(".prc")
            rating = item.select_one(".rev")
            link = item.select_one("a.core")

            if title and price:
                prods.append({
                    "title": title.get_text(strip=True),
                    "price": price.get_text(strip=True),
                    "rating": rating.get_text(strip=True) if rating else "0 stars",
                    "url": "https://www.jumia.ma" + link['href'] if link else "N/A",
                    "source": "Jumia"
                })
        return prods
    
    def scrape_multiple_prods(self, keywords):
        all_data = []

        for word in keywords:
            search_url = f"https://www.jumia.ma/catalog/?q={word.replace(' ','+')}"
            print(f"Crawling Jumia for {word}")

            # Pass the Jumia-specific selector to wait for results
            parsed_html = self.scrape_page(search_url, results_selector="article.prd")
            product_list = self.extract_products_data(parsed_html)

            for p in product_list:
                p["category_search"] = word
            
            all_data.extend(product_list)

            self.human_delay()

        return all_data
    
if __name__ == "__main__":
    scraper = JumiaScraper()
    
    product_categories = ["televiseurs", "pc portable", "appareils photo", "ps5 console"]

    data = scraper.scrape_multiple_prods(product_categories)

    if data:
        # Dynamic path logic: Ensure we point to the project root 'data' folder
        current_file_path = os.path.abspath(__file__)  # engine/Scrapers/jumia.py
        project_root = os.path.dirname(os.path.dirname(os.path.dirname(current_file_path)))
        file_path = os.path.join(project_root, "data", "bronze", "jumia_test.csv")
        
        df = pd.DataFrame(data)

        if os.path.exists(file_path):
            existing_df = pd.read_csv(file_path)
            combined_df = pd.concat([existing_df, df], ignore_index=True)

            combined_df.drop_duplicates(subset=['title', 'source'], keep='first', inplace=True)

            combined_df.to_csv(file_path, index=False)
            added_count = len(combined_df) - len(existing_df)

            print(f"Total items in Bronze: {len(combined_df)} (Added {added_count} new)")
        else:
            # Create directory if missing
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            df.to_csv(file_path, index=False)
            print(f"Created new file with {len(df)} items")
    



