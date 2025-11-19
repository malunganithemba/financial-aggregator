from datetime import datetime
from typing import Any, Dict


def extract_savings_account(raw_data: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "date": datetime.fromisoformat(raw_data["date"]),
        "amount": float(raw_data["amount"]),
        "description": raw_data.get("description", ""),
        "merchant": raw_data.get("merchant", "Unknown"),
    }


def extract_credit_card(raw_data: Dict[str, Any]) -> Dict[str, Any]:
    amount = -abs(float(raw_data["amount"]))
    return {
        "date": datetime.strptime(raw_data["posted_date"], "%Y-%m-%d"),
        "amount": amount,
        "description": raw_data.get("description", ""),
        "merchant": raw_data.get("merchant", "Unknown"),
    }


def extract_rewards(raw_data: Dict[str, Any]) -> Dict[str, Any]:
    points = raw_data.get("points", 0)
    amount = points / 100.0
    return {
        "date": datetime.fromisoformat(raw_data["earned_date"]),
        "amount": amount,
        "description": f"Earned {points} points",
        "merchant": raw_data.get("from", "Rewards Program"),
    }


EXTRACTORS = {
    "savings": extract_savings_account,
    "checking": extract_savings_account,
    "credit_card": extract_credit_card,
    "rewards": extract_rewards,
}


def extract_transaction(source_type: str, raw_data: Dict[str, Any]) -> Dict[str, Any]:
    extractor = EXTRACTORS.get(source_type)
    if not extractor:
        raise ValueError(f"No extractor for: {source_type}")
    return extractor(raw_data)
