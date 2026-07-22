

import pandas as pd
import requests
import os
from rich import print 

#we import our decision engine to generate intelligence reports based on the scraped data
from engine.intelligence.decision_engine import MoroccoDecisionEngine

class TelegramAlerter:
    def __init__(self, bot_token, chat_id):
        self.bot_token = bot_token
        self.chat_id = chat_id

        #Telegram API endpoint
        self.base_url = f"https://api.telegram.org/bot{self.bot_token}/sendMessage"

        self.decision_engine = MoroccoDecisionEngine()

    def send_message(self, text):
        """Fires the message to your phone via Telegram API"""
        payload = {
            "chat_id": self.chat_id,
            "text": text,
        }
        try:
            response = requests.post(self.base_url, json=payload)
            response.raise_for_status()
            print("[green]Message sent successfully![/green]")
        except Exception as e:
            print(f"[red]Failed to send Telegram alert: {e}[/red]")
    
    def scan_and_alert(self, gold_csv_path):
        """
        Scans the Gold layer, passes items through the Decision Engine,
        and alerts you ONLY on 'GO' decisions.
        """
        print("\n[bold cyan]Passing Gold Data through Moroccan Intelligence...[/bold cyan]")

        if not os.path.exists(gold_csv_path):
            print(f"[red]Gold file not found at {gold_csv_path}. Please run the Silver processor first.[/red]")
            return
        
        df = pd.read_csv(gold_csv_path)
        if df.empty:
            print("[yellow]Gold file is empty. No products to analyze.[/yellow]")
            return
        
        count = 0
        for _, row in df.iterrows():
            report = self.decision_engine.analyze_product(
                product_name=row['jumia_product_name'],  
                category="electronics",              
                price_mad=row['jumia_price_mad'],        
                ai_success_score=row['jumia_ai_score']
            )
            if "GO" in report['decision']:
                count += 1

                alts = ", ".join(report['strategy']['suggested_alternatives'])

                # 1. Clean the numbers and force them to be single floats
                try:
                    j_price = float(row['jumia_price_mad'])
                    a_price = float(row['amazon_price_mad'])
                    # Recalculate gap here safely just in case the CSV is messy
                    clean_gap = j_price - a_price 
                except:
                    j_price, a_price, clean_gap = 0.0, 0.0, 0.0

                # 2. Shorten the Amazon title so it doesn't spam your phone screen
                amz_name = str(row['amazon_matched_name'])
                if len(amz_name) > 65:
                    amz_name = amz_name[:65] + "..."

                # 3. Format the alternatives neatly
                alts = ", ".join(report['strategy']['suggested_alternatives'])

                # 4. The Premium Message Template
                msg = (
                    f"*VANGUARD ARBITRAGE ALERT* \n\n"
                    f"*Product:* {report['product']}\n"
                    f"*Amazon Match:* {amz_name}\n"
                    f"*Decision:* {report['decision']} ({report['confidence']}% Confidence)\n\n"
                    f"*Jumia Price:* {j_price:,.2f} MAD\n"
                    f"*Amazon Price:* {a_price:,.2f} MAD\n"
                    f"*Profit Gap:* {clean_gap:,.2f} MAD\n\n"
                    f"*Best Platform:* {report['strategy']['best_channel']}\n"
                    f"*Alternatives:* {alts}\n"
                )
                self.send_message(msg)
                print(f"[green] Sent alert for: {report['product'][:30]}[/green]")
        if count == 0:
            print("[yellow]No GO decisions found in the Gold layer. No alerts sent.[/yellow]")
        else:
            print(f"[bold green]Total GO Alerts Sent: {count}[/bold green]")

if __name__ == "__main__":
    # --- MANUAL TESTING BLOCK ---
    
    # ⚠️ PASTE YOUR KEYS HERE ⚠️
    BOT_TOKEN = "8602441886:AAExnGt9BaiF5A95X_thU9vn1oPxZXDsaz4"
    CHAT_ID = "7781402042"
    
    # Find the root folder
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    gold_file = os.path.join(base_dir, "data", "gold", "market_opportunities.csv")
    
    alerter = TelegramAlerter(bot_token=BOT_TOKEN, chat_id=CHAT_ID)
    alerter.scan_and_alert(gold_file)