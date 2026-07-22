# Market Reviewer - E-Commerce Intelligence & Decision Engine

Market Reviewer is an end-to-end e-commerce market intelligence and analytics suite tailored for the Moroccan e-commerce ecosystem. The system ingests raw market data, processes it through a Medallion Architecture (Bronze, Silver, Gold), and applies machine learning heuristic scoring models to generate actionable product decisions. Users interact with the engine in real-time via a Telegram bot interface.

---

## 1. System Architecture & Conceptual Design

The suite is structured around a multi-layered data architecture designed for reliability, modularity, and real-time query performance.

```
                    +--------------------------------+
                    |   Scrapers / Ingestion Layer   |
                    |   (Amazon, Jumia, Avito, etc.) |
                    +---------------+----------------+
                                    |
                                    v
                     +--------------+---------------+
                     |   Bronze Layer: Raw Output   |
                     |   (SQLite / JSON Payloads)   |
                     +--------------+---------------+
                                    |
                                    v
                     +--------------+---------------+
                     |   Silver Layer: Normalization|
                     |   (Cleaned Products & Prices)|
                     +--------------+---------------+
                                    |
                                    v
                     +--------------+---------------+
                     |   Gold Layer: Intelligence   |
                     |   (Demand Scores & Analytics)|
                     +--------------+---------------+
                                    |
                                    v
  +---------------------------------+---------------------------------+
  |                                                                   |
  v                                                                   v
+-------------------------------+   +---------------------------------+
|   Machine Learning Engine     |   |   Morocco Decision Engine       |
|   (Feature Extraction & Model)|   |   (Weighted Multi-Factor Scoring|
+---------------+---------------+   +----------------+----------------+
                |                                    |
                +-----------------+------------------+
                                  |
                                  v
                  +---------------+---------------+
                  |   Intelligence Bridge         |
                  +---------------+---------------+
                                  |
                                  v
                  +---------------+---------------+
                  |   Telegram Bot Interface      |
                  |   (Aiogram 3.x Framework)     |
                  +-------------------------------+
```

### Data Pipeline (Medallion Pattern)
- Bronze Layer: Stores raw, unformatted scraped product records from platforms such as Jumia, Avito, and Amazon.
- Silver Layer: Cleans, parses, deduplicates, and normalizes product titles, category taxonomies, pricing in MAD (Moroccan Dirham), and seller metrics.
- Gold Layer: Computes aggregated market intelligence, category demand metrics, competition density, and average price distributions.

### Intelligence Core
- Morocco Decision Engine: Evaluates a candidate product across price accessibility thresholds (Budget, Mid-Range, Premium), category demand index, live market keyword buzz, and product quality metrics.
- ML Success Model: Uses an internal feature extraction pipeline to predict the probability of product success and assign risk levels.
- Platform Recommender: Ranks top Moroccan distribution channels (Jumia, Avito, Instagram, Facebook Marketplace) based on reach, seller trust levels, price ranges, and payment strategy (Cash on Delivery / Direct Contact).
- Competitor Monitor: Performs title-based keyword queries against stored Silver-layer product listings to extract real-time market competitors.

---

## 2. Technology Stack

- Language: Python 3.10+
- Database: SQLite3 (using custom DatabaseManager interface)
- Bot Framework: Aiogram 3.x (Asyncio Telegram Bot API)
- Machine Learning & Data Processing: pandas, numpy, scikit-learn
- Generative AI Integration: Google Generative AI (Gemini SDK)
- Environment & Configuration: python-dotenv

---

## 3. Project Structure

```
Product Review/
├── backend/                  # FastAPI & Celery background tasks
├── data/                     # Data stores (Bronze, Silver, Gold, Intelligence)
│   ├── bronze/               # Raw scraped files
│   ├── silver/               # Cleaned CSV records
│   ├── gold/                 # Aggregated analytics CSVs
│   └── intelligence/         # Market config JSON files
├── engine/                   # Core intelligence & analytics package
│   ├── agents/               # Focused agent modules
│   │   ├── ad_copy_generator.py
│   │   ├── competitor_monitor.py
│   │   ├── platform_recommender.py
│   │   └── trend_monitor.py
│   ├── core/                 # Core decision & data management engines
│   │   ├── decision_engine.py
│   │   ├── market_intelligence_manager.py
│   │   ├── medallion_processor.py
│   │   └── watchlist_manager.py
│   ├── db/                   # Database access layer
│   │   └── database_manager.py
│   ├── ml/                   # Machine learning feature extraction & modeling
│   │   ├── features.py
│   │   └── model.py
│   ├── pipelines/            # Master intelligence orchestrator
│   │   └── full_analyzer.py
│   └── scrapers/             # Web scraping modules
├── scripts/                  # Data migration & scanning scripts
├── telegram_bot/             # Async Telegram bot interface
│   ├── handlers/             # Command routers (start, mods, conversation)
│   │   └── mods.py
│   ├── services/             # Service integration bridges
│   │   ├── ai_service.py
│   │   ├── intelligence_bridge.py
│   │   └── predictor_service.py
│   ├── utils/                # Text formatters and validators
│   │   ├── formatter.py
│   │   └── validator.py
│   ├── bot.py                # Main bot entry point
│   └── config.py             # Environment configuration
├── .gitignore
├── requirements.txt
└── README.md
```

---

## 4. Setup & Installation

### Prerequisites
- Python 3.10 or higher
- Git

### Installation Steps

1. Clone the repository:
```bash
git clone https://github.com/SoulaymaneBoulaich/Market-Reviewer.git
cd Market-Reviewer
```

2. Create and activate a virtual environment:
```bash
# On Windows PowerShell
python -m venv venv
.\venv\Scripts\Activate.ps1

# On Linux / macOS
python3 -m venv venv
source venv/bin/activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Create a `.env` file in the root directory:
```env
TELEGRAM_BOT_TOKEN=your_telegram_bot_token_here
GEMINI_API_KEY=your_gemini_api_key_here
ADMIN_IDS=7781402042
```

5. Initialize the database and run data migration:
```bash
python scripts/migrate_to_sql.py
```

---

## 5. Usage & Bot Interface Commands

Run the main bot entry point:
```bash
python telegram_bot/bot.py
```

### Available Telegram Commands

- `/market`
  Fetches general Moroccan market insights including top categories sorted by demand, trending market keywords, current hot products, and price sensitivity thresholds.

- `/trends`
  Lists current high-buzz search keywords and product trends retrieved from the intelligence layer.

- `/analyze [product_name] [price] [category]`
  Evaluates product market fit, price accessibility, and channel placement.
  Example: `/analyze Air Fryer 1200 home kitchen`

- `/predict [product_name] [price] [category]`
  Runs the ML prediction model combined with real-time keyword demand buzz to calculate the success probability and risk level.
  Example: `/predict Korean Sunscreen 250 beauty skincare`

- `/full [product_name] [price] [category]`
  Generates a comprehensive 360-degree intelligence report comprising market fit, ML prediction probability, platform suitability scores, and competitor listings.
  Example: `/full Gaming Laptop 8000 electronics`

- `/adcopy [product_name] [price] [category]`
  Generates localized promotional ad copy tailored for Moroccan social media channels.
  Example: `/adcopy Wireless Earbuds 350 tech`

- `/track [product_name] [price] [category]`
  Saves the specified product to the user's persistent watchlist in the database.

- `/watchlist`
  Displays all products saved in the user's personal watchlist.

- `/refresh`
  Admin command that triggers the Medallion pipeline execution (Bronze -> Silver -> Gold) to update database metrics.
