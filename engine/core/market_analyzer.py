# engine/intelligence/market_analyzer.py

PRICE_SENSITIVITY = {
    "budget": 500,
    "mid_range": 2500,
    "premium": 8000
}

WEIGHTS = {
    "ai_product_quality": 0.40,
    "market_demand": 0.35,
    "price_fit": 0.25
}

CATEGORY_INTELLIGENCE = {
    "electronics": {
        "demand": 0.9,
        "competition": 0.85,
        "best_platforms": ["Jumia", "Electroplanet", "Avito"],
        "alternatives": ["Refurbished tech", "Phone accessories", "Smartwatches"]
    },
    "laptops computers": {
        "demand": 0.8,
        "competition": 0.7,
        "best_platforms": ["Avito", "Jumia"],
        "alternatives": ["PC peripherals", "Laptop cooling pads", "Storage drives"]
    },
    "beauty health": {
        "demand": 0.85,
        "competition": 0.75,
        "best_platforms": ["Instagram", "Jumia", "Local Para-pharmacies"],
        "alternatives": ["Natural oils", "Skincare tools", "Massage equipment"]
    },
    "home kitchen": {
        "demand": 0.75,
        "competition": 0.6,
        "best_platforms": ["Jumia", "Facebook Marketplace"],
        "alternatives": ["Air fryers", "Coffee makers", "Smart lighting"]
    },
    "toys hobbies": {
        "demand": 0.65,
        "competition": 0.45,
        "best_platforms": ["Instagram", "Jumia"],
        "alternatives": ["Educational kits", "Remote control cars", "Board games"]
    },
    "fashion": {
        "demand": 0.95,
        "competition": 0.9,
        "best_platforms": ["Instagram", "TikTok Shop", "Shein-style local resellers"],
        "alternatives": ["Activewear", "Hijab fashion", "Leather goods"]
    },
    "sports outdoors": {
        "demand": 0.55,
        "competition": 0.4,
        "best_platforms": ["Decathlon-style local shops", "Jumia"],
        "alternatives": ["Yoga mats", "Resistance bands", "Hiking gear"]
    }
}

PLATFORM_PROFILES = {
    "Jumia": "Best for new, low-to-mid price items. Nationwide delivery network.",
    "Avito": "Best for electronics and high-ticket items. C2C negotiation culture.",
    "Facebook Marketplace": "High volume, hyper-local. High flaking rate."
}