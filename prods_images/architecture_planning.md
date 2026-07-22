# Architecture Planning: Morocco Product Intelligence Suite

![Project Technical Schema](project_schema.png)

## 1. System Components Diagram
```mermaid
graph TD
    User((Telegram User))
    Bot[Telegram Bot Handlers]
    AI[Gemini AI Service]
    Engine[Market Intelligence Engine]
    DB[(SQLite Database)]
    Scraper[Medallion Processor]
    
    User <--> Bot
    Bot <--> AI
    Bot <--> Engine
    Engine <--> DB
    Scraper --> DB
```

## 2. Database Schema (Normalized)

### 2.1 Market Tables
- `categories`: `id` (PK), `display_name`, `demand`, `competition`, `notes`
- `trending_items`: `id` (PK), `category_id` (FK), `item_name`
- `platforms`: `id` (PK), `reach`, `trust_level`
- `market_config`: `key` (PK), `value`
- `trends`: `id` (PK), `keyword` (Unique), `buzz_score`, `last_updated`

### 2.2 Medallion Tables
- `bronze_raw_products`: `id` (PK), `source`, `raw_payload` (JSON), `scraped_at`
- `silver_products`: `id` (PK), `title`, `price_mad`, `category`, `platform`, `condition`, `normalized_at`
- `gold_market_trends`: `category_id` (PK), `avg_price`, `demand_score`, `competition_score`, `last_updated`

## 3. Data Validation Rules
- **Price**: Must be a positive float.
- **Category ID**: Must exist in the `categories` table.
- **Product Name**: Length limit (max 255 chars), sanitized for SQL/HTML.

## 4. Security Strategy
- **SQL Injection Prevention**: Use ONLY parameterized queries.
- **XSS & Markdown Injection**: All text returned to Telegram must be escaped.
- **Authorization**: Admin-only commands check against `ADMIN_IDS`.
