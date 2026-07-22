import random
import time
from playwright.sync_api import sync_playwright

class BaseScraper:
    def __init__(self):
        self.user_agents = [
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36",
            "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36"
        ]
    
    def get_random_agent(self):
        return random.choice(self.user_agents)

    def human_delay(self, min_s=3, max_s=6):
        """Mimics a human waiting. Slightly longer for Amazon/Jumia."""
        time.sleep(random.uniform(min_s, max_s))

    def scrape_page(self, url, results_selector=None):
        """
        Scrape a page using Playwright.
        
        Args:
            url: The URL to scrape
            results_selector: Optional CSS selector to wait for results
                             (e.g., '.s-result-item' for Amazon, 'article.prd' for Jumia)
        """
        with sync_playwright() as p_sync:
            browser = p_sync.chromium.launch(
                headless=True,  # Set to True for proper automation
                args=["--disable-blink-features=AutomationControlled"]
            )
            
            context = browser.new_context(
                user_agent=self.get_random_agent(),
                viewport={'width': 1920, 'height': 1080}
            )
            
            page = context.new_page()

            # --- THE MAGIC SCRIPT ---
            # This overrides the 'webdriver' property even more deeply
            page.add_init_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")

            try:
                print(f"Navigating to {url}...")
                
                # Change 'networkidle' to 'load' to prevent timeouts
                # We will handle the waiting ourselves
                page.goto(url, wait_until="load", timeout=30000)

                # Wait for results if a selector is provided
                if results_selector:
                    try:
                        page.wait_for_selector(results_selector, timeout=10000)
                    except:
                        print(f"Results selector '{results_selector}' didn't load in time. {url} might be slow or blocking.")
                
                # Small scroll to trigger lazy loading
                page.mouse.wheel(0, 1000)
                self.human_delay(2, 4)
                
                content = page.content()
                return content

            except Exception as e:
                print(f"Playwright Error: {e}")
                return ""
            finally:
                browser.close()