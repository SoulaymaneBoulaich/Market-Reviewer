import google.generativeai as genai
from telegram_bot.config import Config

class AIService:
    def __init__(self):
        genai.configure(api_key=Config.GEMINI_API_KEY)
        self.model = genai.GenerativeModel('gemini-2.0-flash-lite')
        self.chat_sessions = {}

    def get_chat_session(self, user_id):
        if user_id not in self.chat_sessions:
            # System prompt to guide the product discovery
            from engine.core.market_intelligence_manager import MarketIntelligenceManager
            manager = MarketIntelligenceManager()
            market_summary = ", ".join(manager.get_all_categories())
            
            system_instruction = (
                "You are an expert E-commerce and Market Intelligence Assistant for the Moroccan market. "
                "Your goal is to help users find the best products to sell. "
                f"CURRENT MARKET KNOWLEDGE: Your database includes: {market_summary}. "
                "Always favor 'Cash on Delivery' (COD) strategies. "
                "If you suggest a product, be specific about why it works in Morocco. "
                "Encourage users to use `/analyze` or `/predict` for technical deep-dives. "
                "Keep responses professional, proactive, and data-driven."
            )
            chat = self.model.start_chat(history=[])
            try:
                # Send initial system context
                chat.send_message(system_instruction)
                self.chat_sessions[user_id] = chat
            except Exception as e:
                print(f"Error starting chat session: {e}")
                return None
        return self.chat_sessions[user_id]

    async def get_response(self, user_id, message_text):
        chat = self.get_chat_session(user_id)
        try:
            if not chat:
                raise Exception("No chat session available")
            response = await chat.send_message_async(message_text)
            return response.text
        except Exception as e:
            print(f"Gemini API Error: {e}")
            return self.get_offline_response(message_text)

    def get_offline_response(self, user_input):
        """
        A rule-based local intelligence that takes over when the AI quota is reached.
        """
        from engine.core.market_intelligence_manager import MarketIntelligenceManager
        manager = MarketIntelligenceManager()
        categories = manager.get_all_categories()
        
        user_input = user_input.lower()
        
        # General Help/Intro
        if any(x in user_input for x in ["hello", "hi", "hey", "start"]):
            return "👋 *Offline Assistant Mode*\n\nMy AI brain is at its daily Google limit, but I'm still here! \n\nWhat are you looking for? \n- **Trends**: Try `trends` or `market`\n- **Categories**: Try `fashion`, `skincare`, or `electronics`\n- **Analysis**: Use `/analyze`"

        # Trends
        if "trend" in user_input or "market" in user_input or "hot" in user_input:
            from engine.agents.trend_monitor import TrendMonitor
            trends = TrendMonitor().get_top_trends(3)
            trend_text = "\n".join([f"🔥 {t['keyword'].title()} (Buzz: {int(t['buzz_score']*100)}%)" for t in trends])
            return f"📈 *Current Moroccan Trends*:\n\n{trend_text}\n\nUse `/market` for a full breakdown!"

        # Category Matching
        category_map = {
            "fashion": "fashion_streetwear", "clothes": "fashion_streetwear",
            "skincare": "beauty_skincare", "beauty": "beauty_skincare", "cosmetics": "beauty_skincare",
            "tech": "electronics_refurbished", "electronics": "electronics_refurbished", "phone": "electronics_refurbished",
            "kitchen": "home_kitchen_appliances", "home": "home_kitchen_appliances", "appliance": "home_kitchen_appliances"
        }
        
        for key, cat_id in category_map.items():
            if key in user_input:
                data = manager.get_category(cat_id)
                return (
                    f"📊 *Quick Analysis: {data['display_name']}*\n\n"
                    f"🔥 *Demand:* {int(data['demand']*100)}%\n"
                    f"💡 *Trending:* {', '.join(data['trending_items'])}\n"
                    f"🚀 *Strategy:* `{data['best_platforms'][0]}` via COD.\n\n"
                    "Tip: Use `/analyze` for a full price-fit report!"
                )
        
        # Budget
        if "budget" in user_input or "money" in user_input or "mad" in user_input:
            ps = manager.get_price_sensitivity()
            return (
                f"💰 *Moroccan Price Sensitivity*:\n\n"
                f"💸 *Budget:* < {ps['budget']} MAD\n"
                f"🏢 *Mid-Range:* < {ps['mid_range']} MAD\n"
                f"💎 *Premium:* < {ps['premium']} MAD\n\n"
                "Which range fits your business plan?"
            )
