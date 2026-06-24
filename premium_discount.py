from typing import List, Dict, Tuple, Optional


def get_equilibrium(swing_high: float, swing_low: float) -> float:
    return (swing_high + swing_low) / 2


def is_premium(price: float, swing_high: float, swing_low: float) -> bool:
    return price > get_equilibrium(swing_high, swing_low)


def is_discount(price: float, swing_high: float, swing_low: float) -> bool:
    return price < get_equilibrium(swing_high, swing_low)


def get_ote_zone(swing_high: float, swing_low: float, direction: str) -> Dict:
    """OTE = 0.62–0.79 retracement. Best ICT entry zone."""
    rng = swing_high - swing_low
    if direction == "BUY":
        # Retracement from high to low — buy in discount OTE
        ote_high = swing_high - rng * 0.62
        ote_low = swing_high - rng * 0.79
    else:
        # Retracement from low to high — sell in premium OTE
        ote_low = swing_low + rng * 0.62
        ote_high = swing_low + rng * 0.79
    return {"ote_high": ote_high, "ote_low": ote_low, "fib_62": swing_high - rng * 0.62,
            "fib_705": swing_high - rng * 0.705, "fib_79": swing_high - rng * 0.79}


def is_in_ote(price: float, swing_high: float, swing_low: float, direction: str) -> bool:
    ote = get_ote_zone(swing_high, swing_low, direction)
    return ote["ote_low"] <= price <= ote["ote_high"]


def get_po3_phase(candles: List[Dict]) -> str:
    """Power of 3: Accumulation → Manipulation → Distribution."""
    if len(candles) < 20:
        return "unknown"
    recent = candles[-20:]
    highs = [c["high"] for c in recent]
    lows = [c["low"] for c in recent]
    closes = [c["close"] for c in recent]
    rng = max(highs) - min(lows)
    first_third = recent[:7]
    mid_third = recent[7:14]
    last_third = recent[14:]
    first_rng = max(c["high"] for c in first_third) - min(c["low"] for c in first_third)
    mid_rng = max(c["high"] for c in mid_third) - min(c["low"] for c in mid_third)
    last_rng = max(c["high"] for c in last_third) - min(c["low"] for c in last_third)
    # Tight range = accumulation, spike = manipulation, expand = distribution
    if first_rng < rng * 0.3:
        return "accumulation"
    if mid_rng > rng * 0.4 and last_third[-1]["close"] < mid_third[0]["open"]:
        return "manipulation"
    return "distribution"


def score_premium_discount(candles: List[Dict], swings: List[Dict], price: float, direction: str) -> Tuple[int, List[str]]:
    score = 0
    signals = []
    if not swings:
        return 0, []
    highs = [s["price"] for s in swings if s["type"] == "high"]
    lows = [s["price"] for s in swings if s["type"] == "low"]
    if not highs or not lows:
        return 0, []
    sh, sl = max(highs), min(lows)
    if direction == "BUY" and is_discount(price, sh, sl):
        score += 1
        signals.append(f"Price in discount zone (below EQ {get_equilibrium(sh, sl):.2f})")
    if direction == "SELL" and is_premium(price, sh, sl):
        score += 1
        signals.append(f"Price in premium zone (above EQ {get_equilibrium(sh, sl):.2f})")
    if is_in_ote(price, sh, sl, direction):
        score += 1
        ote = get_ote_zone(sh, sl, direction)
        signals.append(f"Price in OTE zone ({ote['ote_low']:.2f} – {ote['ote_high']:.2f})")
    return min(score, 2), signals
