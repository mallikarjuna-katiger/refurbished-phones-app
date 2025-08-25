from typing import Dict, Tuple

# Fee structures
FEES = {
    "X": {"percent": 0.10, "fixed": 0.0},
    "Y": {"percent": 0.08, "fixed": 2.0},
    "Z": {"percent": 0.12, "fixed": 0.0},
}

def min_price_for_profit(base_price: float, min_profit: float, platform: str) -> float:
    f = FEES[platform]
    percent, fixed = f["percent"], f["fixed"]
    # Price needed so that: price*(1-percent) - fixed - base_price >= min_profit
    # => price >= (base_price + min_profit + fixed) / (1 - percent)
    denom = (1.0 - percent)
    if denom <= 0:
        # absurd fees; treat as impossible
        return float("inf")
    price = (base_price + min_profit + fixed) / denom
    return round(price + 1e-9, 2)

def net_payout(price: float, platform: str) -> float:
    f = FEES[platform]
    percent, fixed = f["percent"], f["fixed"]
    return round(price * (1.0 - percent) - fixed, 2)

def auto_prices(base_price: float, min_profit: float) -> Dict[str, float]:
    return {
        p: min_price_for_profit(base_price, min_profit, p)
        for p in ("X", "Y", "Z")
    }
