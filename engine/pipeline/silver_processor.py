"""
SILVER LAYER PROCESSOR
Goal: Transform raw, messy Bronze data into clean, AI-enriched Silver data.
Features: 
1. Price Normalization (MAD Currency)
2. Title Text Cleaning (Noise Removal)
3. NLP-based Success Scoring (BERT)
"""

import pandas as pd
import re 
from transformers import pipeline
from rich import print
import gc
import os

class SilverProcessor:
    def __init__(self):
        """
        Initializes the NLP pipeline using a pre-trained Multilingual BERT model.
        This model is trained on 100+ languages, making it perfect for Jumia's 
        mix of French, English, and Darija product titles.
        """
        print("[bold blue]Loading NLP model...[/bold blue]")
        self.sentiment_task = pipeline(
            "sentiment-analysis",
            model="nlptown/bert-base-multilingual-uncased-sentiment"
        )
    
    def clean_price(self, price):
        """
        Solves Problem 1: Converting messy price strings into floats.
        Handles: "1.344,00 DH", "500 Dhs", or raw numbers.
        """
        if pd.isna(price) or price == "N/A":
            return 0.0
        try:
            # Step A: Standardize casing and remove currency symbols/spaces
            p_str = str(price).upper().replace('DHS', '').replace('DH', '').replace(' ', '')
            
            # Step B: Handle the Moroccan decimal format.
            # We replace ',' with '.' so Python's float() can read it.
            p_str = p_str.replace(',', '.')

            # Step C: Handle multiple dots (e.g., 1.344.00)
            # In Big Data, thousands separators are common. We keep only the LAST dot as the decimal.
            if p_str.count('.') > 1:
                parts = p_str.split('.')
                p_str = "".join(parts[:-1]) + "." + parts[-1]
            
            # Step D: Final Regex to ensure no hidden characters remain
            p_str = re.sub(r'[^\d.]', '', p_str)

            return float(p_str) if p_str else 0.0
        except Exception as e:
            print(f"[red]Error cleaning price {price}: {e}[/red]")
            return 0.0
    
    def clean_title(self, title):
        """
        Solves Problem 2: Removing 'Marketing Noise' from titles.
        Helps the NLP model focus on the actual product features.
        """
        if pd.isna(title):
            return ""
        
        # Define patterns of words that don't add value to data analysis
        noise_words = [r'- NEW', r'PROMOTION', r'BEST PRICE', r'OFFER', r'TOP QUALITY', r'EXCLUSIVITÉ']
        clean_t = title.upper()

        # Step E: Use Regular Expressions (Regex) to strip out noise
        for word in noise_words:
            clean_t = re.sub(word, '', clean_t, flags=re.IGNORECASE)
        
        return clean_t.strip()
    
    def sentiment_score(self, text):
        """
        Solves Problem 3: Predicting product appeal using AI.
        Input: Product Title
        Output: A score between 0.0 (Poor) and 1.0 (Excellent)
        """
        try:
            # Step F: Run the BERT model on the first 512 characters (Model limit)
            result = self.sentiment_task(text[:512])[0]

            # Step G: The model returns "1 star" to "5 stars". 
            # We extract the integer and normalize it to a 0-1 range for math.
            stars = int(result['label'].split()[0])
            return stars / 5.0
        except:
            # Fallback to neutral score (0.5) if NLP fails
            return 0.5
    
    def process(self, input_path, output_path):
        """
        The main ETL (Extract, Transform, Load) Orchestrator.
        """
        print(f"Processing Bronze data from: {input_path}")
        data = pd.read_csv(input_path)

        # Step 1: Clean Titles (Do this BEFORE sentiment for better AI accuracy)
        data['title'] = data['title'].apply(self.clean_title)

        # Step 2: Normalize Prices to float64
        data['price_cleaned'] = data["price"].apply(self.clean_price)
        
        # Step 3: Type Enforcement
        # Ensures the entire column is numeric to avoid math errors
        data['price_cleaned'] = pd.to_numeric(data['price_cleaned'], errors="coerce").fillna(0.0)
        print(f"Data Type Verification: {data['price_cleaned'].dtype}")

        # Step 4: Run AI Analysis
        print("[yellow]Running NLP on product titles...[/yellow]")
        data['title_sentiment'] = data["title"].apply(self.sentiment_score)

        # Step 5: Success Indicator Calculation
        # Business Logic: Success is high when sentiment is high AND price is competitive.
        # Formula: (70% weight on Quality) + (30% weight on Price value)
        data["success_score"] = (data["title_sentiment"] * 0.7) + (0.3 / (data["price_cleaned"] + 1))

        # Step 6: Load to Silver
        data.to_csv(output_path, index=False)
        print(f"[bold green]Success![/bold green] Silver Layer saved to {output_path}")

    def process_amazon(self, input_path, output_path):
        """
        Specialized ETL for Amazon Global data (Morocco Region).
        1. Cleans titles.
        2. Normalizes prices (Handles MAD and potential USD).
        3. Extracts numeric rating from '4.2 out of 5 stars'.
        """
        print(f"Processing Amazon Bronze data from: {input_path}")
        if not os.path.exists(input_path):
            print(f"[red] Error: {input_path} not found![/red]")
            return

        data = pd.read_csv(input_path)

        # 1. Clean Titles
        data['title'] = data['title'].apply(self.clean_title)

        # 2. Clean Prices
        # Reintroduce USD-to-DHS conversion logic for prices below 1500
        data['price_cleaned'] = data["price"].apply(self.clean_price)
        data['price_cleaned'] = data['price_cleaned'].apply(lambda x: x * 10.15 if 0 < x < 1500 else x)
        
        # 3. Clean Ratings: Convert "4.5 out of 5 stars" -> 4.5
        def extract_rating(rating_str):
            if pd.isna(rating_str) or rating_str == "N/A":
                return 0.0
            try:
                # Extracts the first number from the string
                return float(rating_str.split()[0].replace(',', '.'))
            except:
                return 0.0

        data['rating_numeric'] = data['rating'].apply(extract_rating)

        # 4. AI Sentiment Analysis
        print("[yellow]Running NLP on Amazon product titles...[/yellow]")
        data['title_sentiment'] = data["title"].apply(self.sentiment_score)

        # 5. Success Score
        # Formula: Sentiment + High Rating - (Price factor)
        # We normalize rating to 0-1 scale by dividing by 5
        data["success_score"] = (data["title_sentiment"] * 0.5) + \
                               ((data["rating_numeric"] / 5.0) * 0.3) + \
                               (0.2 / (data["price_cleaned"] / 1000 + 1))

        # 6. Save
        data.to_csv(output_path, index=False)
        print(f"[bold green]Success![/bold green] Amazon Silver saved to {output_path}")

    def unload_model(self):
        """
        Clears the heavy BERT model from RAM to keep the PC fast between runs.
        """
        print("[yellow]Unloading NLP model from RAM...[/yellow]")
        if hasattr(self, 'sentiment_task'):
            del self.sentiment_task # Delete the model object
            
        gc.collect() # Force Python to free the memory
        print("[green]RAM cleared successfully.[/green]")

if __name__ == "__main__":
    processor = SilverProcessor()
    
    # --- DYNAMIC PATH LOGIC ---
    # Finds the root directory (Product Review)
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    
    # 1. JUMIA PATHS
    jumia_input = os.path.join(base_dir, "data", "bronze", "jumia_test.csv")
    jumia_output = os.path.join(base_dir, "data", "silver", "jumia_silver.csv")
    
    # 2. AMAZON PATHS
    amazon_input = os.path.join(base_dir, "data", "bronze", "amazon_test.csv")
    amazon_output = os.path.join(base_dir, "data", "silver", "amazon_silver.csv")
    
    # --- EXECUTION ---
    
    # Process Jumia
    if os.path.exists(jumia_input):
        print("[bold cyan]Processing Jumia...[/bold cyan]")
        processor.process(jumia_input, jumia_output)
    else:
        print(f"[bold red]Skip Jumia: File not found at {jumia_input}[/bold red]")

    # Process Amazon
    if os.path.exists(amazon_input):
        print("\n[bold cyan]Processing Amazon...[/bold cyan]")
        processor.process_amazon(amazon_input, amazon_output)
    else:
        print(f"[bold red]Skip Amazon: File not found at {amazon_input}[/bold red]")

    # Final Cleanup
    processor.unload_model()