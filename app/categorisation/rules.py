CATEGORY_RULES = {
    "groceries": ["boxer", "shoprite", "spar", "market", "woolworths"],
    "dining": ["restaurant", "spur", "mcdonald", "pizza", "kfc", "nandos"],
    "transportation": ["uber", "bolt", "gas", "shell", "engen", "altron", "total"],
    "shopping": ["takealot", "online"],
    "entertainment": ["netflix", "spotify", "cinema", "itunes", "showmax", "dstv"],
    "rewards": ["cashback", "points", "rewards"],
}


def categorise(merchant: str, description: str, source_type: str) -> str:
    text = f"{merchant} {description}".lower()

    for category, keywords in CATEGORY_RULES.items():
        for keyword in keywords:
            if keyword in text:
                return category

    if source_type == "rewards":
        return "rewards"

    return "other"
