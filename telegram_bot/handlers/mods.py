from aiogram import Router, types, F
from aiogram.filters import Command
from telegram_bot.services.intelligence_bridge import IntelligenceBridge
from telegram_bot.services.predictor_service import ProductPredictor
from engine.pipelines.full_analyzer import FullAnalyzer
from engine.agents.ad_copy_generator import AdCopyGenerator
from engine.core.watchlist_manager import WatchlistManager
from telegram_bot.utils.formatter import format_report, escape_markdown
from telegram_bot.utils.validator import sanitize_input, validate_price
from telegram_bot.config import Config
from engine.agents.trend_monitor import TrendMonitor
import logging

router = Router()
intel_bridge = IntelligenceBridge()
predictor = ProductPredictor()


def parse_product_args(message_text: str):
    """
    Smart argument parser for commands with format:
      /cmd [product name with spaces] [price] [category with spaces]

    Strategy: find the FIRST token that is a valid positive number — that is the
    price. Everything before it is the product name, everything after is the category.

    Returns (name, price, category) or raises ValueError with a hint message.
    """
    # Strip the /command prefix
    parts = message_text.split(maxsplit=1)
    if len(parts) < 2 or not parts[1].strip():
        raise ValueError("missing_args")

    tokens = parts[1].strip().split()

    price_idx = None
    for i, token in enumerate(tokens):
        try:
            val = float(token)
            if val >= 0:
                price_idx = i
                break
        except ValueError:
            continue

    if price_idx is None:
        raise ValueError("no_price")
    if price_idx == 0:
        raise ValueError("no_name")
    if price_idx == len(tokens) - 1:
        raise ValueError("no_category")

    name = sanitize_input(" ".join(tokens[:price_idx]))
    price = float(tokens[price_idx])
    category = sanitize_input(" ".join(tokens[price_idx + 1:]))
    return name, price, category


USAGE_HINT = (
    "Usage: `/{cmd} [product name] [price] [category]`\n"
    "Example: `/analyze Air Fryer 1200 home kitchen`\n"
    "_Product name and category can have spaces_"
)


@router.message(Command("market"))
async def mod_market(message: types.Message):
    try:
        context = intel_bridge.get_market_context()

        # Real display_names from DB sorted by demand
        cats = ", ".join(context['popular_categories'][:5])

        tm = TrendMonitor()
        top_trends = tm.get_top_trends(3)
        trend_text = "\n".join([
            f"\U0001f525 {escape_markdown(t['keyword'].title())} \\({int(t['buzz_score'] * 100)}%\\)"
            for t in top_trends
        ])

        ps = context['price_sensitivity']

        # Hot items from trending_items table
        hot_items = context.get('hot_items', [])
        if hot_items:
            hot_text = "\n".join([
                f"\u2022 {escape_markdown(item['item_name'])} \\({escape_markdown(item['category_name'])}\\)"
                for item in hot_items[:5]
            ])
        else:
            hot_text = "_No hot items data yet — run /refresh to sync_"

        text = (
            "*\U0001f1f2\U0001f1e6 Moroccan Market Insights*\n\n"
            f"*Top Categories \\(by demand\\):*\n{escape_markdown(cats)}\n\n"
            "*Trending Keywords:*\n"
            f"{trend_text}\n\n"
            "*Hot Products Right Now:*\n"
            f"{hot_text}\n\n"
            "*Price Thresholds:*\n"
            f" \\- Budget: under {ps.get('budget', 500)} MAD\n"
            f" \\- Mid\\-Range: under {ps.get('mid_range', 2500)} MAD\n"
            f" \\- Premium: under {ps.get('premium', 8000)} MAD"
        )
        await message.answer(text, parse_mode="MarkdownV2")
    except Exception as e:
        logging.error(f"Error in mod_market: {e}")
        await message.answer("\u274c Error retrieving market insights. Please try again later.")


@router.message(Command("trends"))
async def mod_trends(message: types.Message):
    try:
        tm = TrendMonitor()
        trends = tm.get_top_trends(10)

        if not trends:
            await message.answer("No trends found in the database.")
            return

        trend_list = "\n".join([
            f"\u2022 *{escape_markdown(t['keyword'].title())}*: {int(t['buzz_score'] * 100)}% buzz"
            for t in trends
        ])
        text = (
            f"\U0001f4c8 *Current Moroccan Trends:*\n\n"
            f"{trend_list}\n\n"
            "_Data source: SQL Intelligence Layer_"
        )
        await message.answer(text, parse_mode="MarkdownV2")
    except Exception as e:
        logging.error(f"Error in mod_trends: {e}")
        await message.answer("\u274c Error retrieving trends.")


@router.message(Command("refresh"))
async def mod_refresh(message: types.Message):
    if message.from_user.id not in Config.ADMIN_IDS:
        await message.answer("\U0001f6ab Unauthorized. This command is restricted to administrators.")
        return

    await message.bot.send_chat_action(chat_id=message.chat.id, action="typing")

    try:
        from engine.core.medallion_processor import MedallionProcessor
        processor = MedallionProcessor()

        silver_count = processor.bronze_to_silver()
        processor.silver_to_gold()
        sync_count = processor.gold_to_intelligence()

        text = (
            "\U0001f504 *Medallion Pipeline Executed*\n\n"
            f"\u2705 Cleaned {silver_count} items (Silver)\n"
            f"\u2705 Updated {sync_count} categories (Gold)\n\n"
            "Intelligence layer is now synchronized."
        )
        await message.answer(text, parse_mode="Markdown")
    except Exception as e:
        logging.error(f"Error in mod_refresh: {e}")
        await message.answer("\u274c Pipeline execution failed. See logs for details.")


@router.message(Command("analyze"))
async def mod_analyze(message: types.Message):
    try:
        name, price, category = parse_product_args(message.text)
    except ValueError as e:
        hint = USAGE_HINT.format(cmd="analyze")
        await message.answer(hint, parse_mode="Markdown")
        return

    try:
        report = intel_bridge.analyze(name, category, price)
        await message.answer(format_report(report), parse_mode="MarkdownV2")
    except Exception as e:
        logging.error(f"Error in mod_analyze: {e}")
        await message.answer("\u274c Analysis failed.")


@router.message(Command("predict"))
async def mod_predict(message: types.Message):
    try:
        name, price, category = parse_product_args(message.text)
    except ValueError:
        hint = USAGE_HINT.format(cmd="predict")
        await message.answer(hint, parse_mode="Markdown")
        return

    await message.bot.send_chat_action(chat_id=message.chat.id, action="typing")

    try:
        prediction = await predictor.predict_success(name, category, price)
        emoji = "\U0001f680" if prediction['prediction'] == "SUCCESS" else "\u26a0\ufe0f"

        prob_val = float(prediction['probability'])
        prob_str = escape_markdown(f"{prob_val:.1f}")
        buzz_str = escape_markdown(f"{int(prediction.get('buzz_score', 0) * 100)}%")
        text = (
            f"*ML Prediction Report*\n\n"
            f"*Product:* {escape_markdown(name)}\n"
            f"*Category:* {escape_markdown(category)}\n"
            f"*Price:* {escape_markdown(str(price))} MAD\n\n"
            f"*Outcome:* {escape_markdown(prediction['prediction'])} {emoji}\n"
            f"*Success Probability:* {prob_str}%\n"
            f"*Market Buzz:* {buzz_str}\n"
            f"*Risk Level:* {escape_markdown(prediction['risk_level'])}\n\n"
            "_This prediction uses ML model weights based on live Moroccan market data\\._"
        )
        await message.answer(text, parse_mode="MarkdownV2")
    except Exception as e:
        logging.error(f"Error in mod_predict: {e}")
        await message.answer("\u274c Prediction engine error.")


@router.message(Command("full"))
async def mod_full(message: types.Message):
    try:
        name, price, category = parse_product_args(message.text)
    except ValueError:
        hint = USAGE_HINT.format(cmd="full")
        await message.answer(hint, parse_mode="Markdown")
        return

    await message.bot.send_chat_action(chat_id=message.chat.id, action="typing")

    try:
        analyzer = FullAnalyzer()
        report = analyzer.run_360_analysis(name, category, price)

        platforms_text = "\n".join([
            f"*{escape_markdown(p['platform'])}* \\(Score: {escape_markdown(str(p['score']))}\\) \\- {escape_markdown(p['strategy'])}"
            for p in report['platforms']
        ])
        competitors_text = "\n".join([
            f"{escape_markdown(c['title'])} \\- {escape_markdown(str(c['price']))} MAD \\({escape_markdown(c['platform'])}\\)"
            for c in report['competitors']
        ])

        prob_val = float(report['ml_prediction']['success_probability'])
        prob_str = escape_markdown(f"{prob_val:.1f}")
        confidence_val = float(report['summary']['confidence'])
        confidence_str = escape_markdown(f"{confidence_val:.1f}")
        text = (
            f"\U0001f31f *360\u00b0 INTELLIGENCE REPORT*\n\n"
            f"*Product:* {escape_markdown(name)}\n"
            f"*Success Prob:* {prob_str}%\n"
            f"*Risk:* {escape_markdown(report['ml_prediction']['risk'])}\n\n"
            f"*Top Platforms to Publish:*\n{platforms_text}\n\n"
            f"*Competitor Check:*\n{competitors_text}\n\n"
            f"*Market Fit:* {escape_markdown(report['summary']['decision'])} \\({confidence_str}%\\)\n\n"
            "_This analysis combines Market Data, ML Models, and Platform Scoring\\._"
        )
        await message.answer(text, parse_mode="MarkdownV2")
    except Exception as e:
        logging.error(f"Error in mod_full: {e}")
        await message.answer("\u274c 360\u00b0 Analysis failed. Please try a simpler report.")


@router.message(Command("adcopy"))
async def mod_adcopy(message: types.Message):
    try:
        name, price, category = parse_product_args(message.text)
    except ValueError:
        hint = USAGE_HINT.format(cmd="adcopy")
        await message.answer(hint, parse_mode="Markdown")
        return

    try:
        generator = AdCopyGenerator()
        copies = generator.generate(name, str(price), category)

        await message.answer("\U0001f4dd *Generating High\\-Converting Ad Copy for Morocco\\.\\.\\.*", parse_mode="MarkdownV2")
        for copy in copies:
            await message.answer(escape_markdown(copy), parse_mode="MarkdownV2")
    except Exception as e:
        logging.error(f"Error in mod_adcopy: {e}")
        await message.answer("\u274c Ad copy generation failed.")


@router.message(Command("track"))
async def mod_track(message: types.Message):
    try:
        name, price, category = parse_product_args(message.text)
    except ValueError:
        hint = USAGE_HINT.format(cmd="track")
        await message.answer(hint, parse_mode="Markdown")
        return

    try:
        wm = WatchlistManager()
        wm.add_to_watchlist(message.from_user.id, name, category, price)
        await message.answer(
            f"\u2705 *{escape_markdown(name)}* has been added to your watchlist\\!\n\nI will monitor this product for you\\.",
            parse_mode="MarkdownV2"
        )
    except Exception as e:
        logging.error(f"Error in mod_track: {e}")
        await message.answer("\u274c Failed to add to watchlist.")


@router.message(Command("watchlist"))
async def mod_watchlist(message: types.Message):
    try:
        wm = WatchlistManager()
        items = wm.get_watchlist(message.from_user.id)

        if not items:
            await message.answer("Your watchlist is empty\\! Use `/track` to add products\\.", parse_mode="MarkdownV2")
            return

        text = "\U0001f4cb *Your Product Watchlist:*\n\n"
        for item in items:
            p_name = escape_markdown(item['product_name'])
            p_cat = escape_markdown(item['category'])
            p_price = escape_markdown(str(item['price']))
            text += f"\u2022 *{p_name}* \\- {p_price} MAD \\({p_cat}\\)\n"

        await message.answer(text, parse_mode="MarkdownV2")
    except Exception as e:
        logging.error(f"Error in mod_watchlist: {e}")
        await message.answer("\u274c Error retrieving watchlist.")
