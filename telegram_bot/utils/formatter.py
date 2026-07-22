import re


def escape_markdown(text) -> str:
    """
    Escapes special characters for Telegram MarkdownV2.
    Accepts any type and coerces to string first to prevent TypeError crashes.
    """
    text = str(text)
    escape_chars = r'_*[]()~`>#+-=|{}.!'
    return re.sub(f'([{re.escape(escape_chars)}])', r'\\\1', text)


def format_report(report) -> str:
    """
    Formats the intelligence report for Telegram MarkdownV2.
    """
    decision_emoji = "✅" if report['decision'] == "GO" else "❌"
    target_price = report['strategy']['target_price_mad']
    price_str = escape_markdown(f"{float(target_price):,.2f}")
    confidence_str = escape_markdown(f"{float(report['confidence']):.1f}")

    text = (
        f"📊 *Intelligence Report*\n\n"
        f"📦 *Product:* {escape_markdown(report['product'])}\n"
        f"🎯 *Decision:* {escape_markdown(report['decision'])} {decision_emoji}\n"
        f"📈 *Confidence:* {confidence_str}%\n\n"
        f"💰 *Target Price:* {price_str} MAD\n"
        f"🏢 *Best Channel:* {escape_markdown(report['strategy']['best_channel'])}\n"
        f"💡 *Alternatives:* {escape_markdown(', '.join(report['strategy']['suggested_alternatives']))}\n"
    )
    return text
