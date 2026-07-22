#!/bin/bash

# --- Morocco Product Intelligence Suite Automation ---
# This script ensures the environment is set up correctly before launching the bot.

echo "🚀 Initializing Morocco Product Intelligence Bot..."

# 1. Set Python Path to current directory
export PYTHONPATH=$PYTHONPATH:.

# 2. Check if .env exists
if [ ! -f .env ]; then
    echo "⚠️  Warning: .env file not found. Ensure your TELEGRAM_BOT_TOKEN and GEMINI_API_KEY are set."
fi

# 3. Start the Bot
echo "📡 Connecting to Telegram and Intelligence Layer..."
python telegram_bot/bot.py
