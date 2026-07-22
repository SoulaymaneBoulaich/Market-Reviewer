from aiogram import Router, types, F
from telegram_bot.services.ai_service import AIService
from telegram_bot.services.intelligence_bridge import IntelligenceBridge
from telegram_bot.utils.formatter import format_report

router = Router()
ai_service = AIService()
intel_bridge = IntelligenceBridge()

@router.message(F.text)
async def handle_conversation(message: types.Message):
    print(f"Received: {message.text} from {message.from_user.id}")
    
    user_input = message.text
    user_id = message.from_user.id
    
    # Get response from AI Service (includes Offline Fallback)
    response = await ai_service.get_response(message.from_user.id, message.text)
    await message.answer(response, parse_mode="Markdown")

    # Logic to detect if we should provide a specific intelligence report
    # This is a simple heuristic: if Gemini mentions a specific product and price, 
    # or if we want to augment the conversation.
    # For now, we'll keep it conversational, but we could add tool-use logic here.
