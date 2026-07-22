import re

def sanitize_input(text, max_length=100):
    """
    Sanitizes string input:
    1. Truncates to max_length.
    2. Removes potentially dangerous characters.
    3. Whitelists alphanumeric and basic punctuation.
    """
    if not text:
        return ""
    
    # Truncate
    text = text[:max_length]
    
    # Remove anything that isn't alphanumeric, space, or basic punctuation
    # Allowing Arabic characters as well for Moroccan market
    text = re.sub(r'[^\w\s\-\.\,\?\!\(\)\[\]\u0600-\u06FF]', '', text)
    
    return text.strip()

def validate_price(price_str):
    """Validates that price is a positive number."""
    try:
        price = float(price_str)
        if price < 0:
            return None
        return price
    except (ValueError, TypeError):
        return None
