from aiogram import Router, types, F
from aiogram.filters import CommandStart
from telegram_bot.utils.formatter import escape_markdown

router = Router()

@router.message(CommandStart())
async def cmd_start(message: types.Message):
    print(f"Received /start from {message.from_user.id}")
    
    # Create Inline Keyboard
    kb = [
        [
            types.InlineKeyboardButton(text="🔥 Trending Niches", callback_data="market_trends"),
            types.InlineKeyboardButton(text="🧠 Predict Success", callback_data="predict_info")
        ],
        [
            types.InlineKeyboardButton(text="💬 Start Discovery Chat", callback_data="start_chat")
        ]
    ]
    keyboard = types.InlineKeyboardMarkup(inline_keyboard=kb)

    welcome_text = (
        "👋 *Welcome to Morocco Product Intelligence v2.0!*\n\n"
        "I am your advanced assistant for the Moroccan E-commerce market.\n\n"
        "🚀 *What can I do for you?*\n"
        "• **Analyze** any product with real Moroccan data.\n"
        "• **Predict** success using our new ML models.\n"
        "• **Discover** trending categories (Fashion, Tech, Beauty).\n\n"
        "Choose an option below or just talk to me!"
    )
    await message.answer(welcome_text, parse_mode="Markdown", reply_markup=keyboard)

@router.callback_query(F.data == "market_trends")
async def cb_market(callback: types.CallbackQuery):
    await callback.message.answer("Check out `/market` for the latest trends!")
    await callback.answer()

@router.callback_query(F.data == "predict_info")
async def cb_predict(callback: types.CallbackQuery):
    await callback.message.answer("To predict success, use: `/predict [product] [price] [category]`")
    await callback.answer()

@router.callback_query(F.data == "start_chat")
async def cb_chat(callback: types.CallbackQuery):
    await callback.message.answer("I'm ready! What niche or product are you interested in today?")
    await callback.answer()
