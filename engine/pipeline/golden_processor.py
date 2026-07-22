import pandas as pd
from rapidfuzz import process, fuzz
from rich import print
import os

class GoldenProcessor:
    def __init__(self, threshold=65):
        """
        Threshold: How similar titles must be considered a match.
        65 is a sweet spot for tech products...
        """
        self.threshold = threshold

    def find_matches(self, jumia_path, amazon_path, gold_path):
        print("[bold gold] Initializing Gold Layer...[/bold gold]")

        if not os.path.exists(jumia_path) or not os.path.exists(amazon_path):
            print("[red]Error: One or both input files not found![/red]")
            return
        
        #Load silver Layer:
        jumia_silver = pd.read_csv(jumia_path)
        amazon_silver = pd.read_csv(amazon_path)

        res = []
        print(f"Cross-refrencing {len(jumia_silver)} Jumia items against the Amazon catalog...")

        # Fuzzy Matching engine
        for _,j_row in jumia_silver.iterrows():
            j_title = str(j_row['title'])

            match = process.extractOne(
                j_title,
                amazon_silver['title'].astype(str),
                scorer = fuzz.token_set_ratio
            )

            #If match meets our standard, calculate the economics
            if match and match[1] >= self.threshold:
                a_row = amazon_silver.iloc[match[2]]

                #Formula: Jumia Price - Amazon Price
                price_diff = jumia_silver["price_cleaned"] - amazon_silver["price_cleaned"]

                #Calculate ROI/Savings
                if j_row['price_cleaned'] > 0:
                    saving_pct = (price_diff / j_row['price_cleaned']) * 100
                else:
                    saving_pct = 0
                
                res.append({
                    "jumia_product_name": j_title,
                    "amazon_matched_name": a_row['title'],
                    "jumia_price_mad": j_row['price_cleaned'],
                    "amazon_price_mad": a_row['price_cleaned'],
                    "price_gap_mad": round(price_diff, 2),
                    "savings_percentage": f"{round(saving_pct, 1)}%",
                    "jumia_ai_score": round(j_row['success_score'], 2),
                    "match_confidence": round(match[1], 1)
                })
                gold_df = pd.DataFrame(res)
                if not gold_df.empty:
                # Sort to show the highest profit margins at the top
                    gold_df = gold_df.sort_values(by="price_gap_mad", ascending=False)
                    
                    # Ensure the directory exists before saving
                    os.makedirs(os.path.dirname(gold_path), exist_ok=True)
                    gold_df.to_csv(gold_path, index=False)
                    
                    print(f"[bold green]GOLD LAYER COMPLETE![/bold green] Found {len(gold_df)} cross-market matches.")
                    print(f"Dashboard data saved to: {gold_path}")
if __name__ == "__main__":
    # --- DYNAMIC PATH LOGIC ---
    # Finds the root directory regardless of where you run it
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    
    j_silver = os.path.join(base_dir, "data", "silver", "jumia_silver.csv")
    a_silver = os.path.join(base_dir, "data", "silver", "amazon_silver.csv")
    g_output = os.path.join(base_dir, "data", "gold", "market_opportunities.csv")

    # Instantiate and Run
    processor = GoldenProcessor(threshold=65)
    processor.find_matches(j_silver, a_silver, g_output)
