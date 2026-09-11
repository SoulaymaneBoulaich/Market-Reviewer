import asyncio
import logging
import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

from telegram_bot.config import Config
from telegram_bot.handlers import start, conversation, mods

# Configure logging
logging.basicConfig(level=logging.INFO, stream=sys.stdout)

async def main():
    print("Initializing bot...")
    # Initialize Bot without strict defaults first
    bot = Bot(token=Config.TELEGRAM_BOT_TOKEN)
    dp = Dispatcher()

    # Register routers explicitly
    print("Registering handlers...")
    dp.include_router(start.router)
    dp.include_router(mods.router)
    dp.include_router(conversation.router)

    print("Bot is starting to poll...")
    # Clear any pending updates
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Bot stopped by user.")
