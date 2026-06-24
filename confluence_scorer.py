from typing import List, Dict, Tuple
from datetime import datetime, timezone

from engine.swing_points import detect_swings
from engine.market_structure import score_market_structure, get_trend
from engine.order_blocks import score_order_blocks
from engine.fvg import score_fvg
from engine.liquidity import score_liquidity
from engine.killzones import score_killzones
from engine.premium_discount import score_premium_discount, get_po3_phase
from engine.supply_demand import score_supply_demand
from engine.fibonacci import score_fibonacci
from engine.key_levels import score_key_levels
from engine.trendlines import score_trendlines
from engine.candlestick_patterns import score_candlestick_patterns
from engine.chart_patterns import score_chart_patterns
from engine.harmonic_patterns import score_harmonics
from engine.divergence import score_divergence
from engine.indicators import compute_all, get_latest


GRADE_THRESHOLDS = {
    "A+": 25, "A": 18, "B": 12, "C": 7
}


def determine_direction(candles: List[Dict], swings: List[Dict], indicators: Dict) -> str:
    """Determine likely trade direction from HTF trend + indicators."""
    trend = get_trend(swings)
    rsi = get_latest(indicators.get("rsi", []), 50)
    macd_hist = get_latest(indicators.get("macd", {}).get("histogram", []), 0)
    ema21 = get_latest(indicators.get("ema21", []), 0)
    ema50 = get_latest(indicators.get("ema50", []), 0)
    price = candles[-1]["close"] if candles else 0

    bull_score = 0
    bear_score = 0

    if trend == "bullish": bull_score += 2
    if trend == "bearish": bear_score += 2
    if rsi < 40: bull_score += 1
    if rsi > 60: bear_score += 1
    if macd_hist > 0: bull_score += 1
    if macd_hist < 0: bear_score += 1
    if ema21 > ema50: bull_score += 1
    if ema21 < ema50: bear_score += 1
    if price > ema21 > ema50: bull_score += 1
    if price < ema21 < ema50: bear_score += 1

    if bull_score > bear_score:
        return "BUY"
    if bear_score > bull_score:
        return "SELL"
    return "NO_TRADE"


def score_confluence(candles: List[Dict], daily_candles: List[Dict] = None,
                     dt: datetime = None, direction: str = None) -> Dict:
    if dt is None:
        dt = datetime.now(timezone.utc)
    if not candles:
        return {"total_score": 0, "max_score": 34, "grade": "NO_TRADE", "direction": "NO_TRADE", "breakdown": {}}

    price = candles[-1]["close"]
    swings = detect_swings(candles)
    indicators = compute_all(candles)

    if direction is None:
        direction = determine_direction(candles, swings, indicators)

    if direction == "NO_TRADE":
        return {"total_score": 0, "max_score": 34, "grade": "NO_TRADE",
                "direction": "NO_TRADE", "breakdown": {}, "price": price}

    rsi_vals = indicators.get("rsi", [])
    macd_hist = indicators.get("macd", {}).get("histogram", [])

    # Score all layers
    ms_score, ms_sigs = score_market_structure(swings, candles)
    kz_score, kz_sigs = score_killzones(dt)
    liq_score, liq_sigs = score_liquidity(candles, swings, price, direction)
    ob_score, ob_sigs = score_order_blocks(candles, swings, price, direction)
    fvg_score, fvg_sigs = score_fvg(candles, price, direction)
    pd_score, pd_sigs = score_premium_discount(candles, swings, price, direction)
    sd_score, sd_sigs = score_supply_demand(candles, price, direction)
    cp_score, cp_sigs = score_chart_patterns(candles, direction)
    harm_score, harm_sigs = score_harmonics(candles, swings, price, direction)
    cs_score, cs_sigs = score_candlestick_patterns(candles, direction)
    div_score, div_sigs = score_divergence(candles, rsi_vals, macd_hist, direction)
    fib_score, fib_sigs = score_fibonacci(swings, price, direction)
    kl_score, kl_sigs = score_key_levels(daily_candles or candles, candles, price)
    tl_score, tl_sigs = score_trendlines(swings, price, direction)

    # PO3 bonus
    po3 = get_po3_phase(candles)
    po3_score = 2 if (po3 == "accumulation" and direction == "BUY") or \
                    (po3 == "distribution" and direction == "SELL") else \
                1 if po3 == "manipulation" else 0
    po3_sigs = [f"PO3 phase: {po3}"] if po3_score > 0 else []

    total = (ms_score + kz_score + liq_score + ob_score + fvg_score +
             pd_score + sd_score + cp_score + harm_score + cs_score +
             div_score + fib_score + kl_score + tl_score + po3_score)

    # Determine grade
    grade = "NO_TRADE"
    for g, threshold in GRADE_THRESHOLDS.items():
        if total >= threshold:
            grade = g
            break

    return {
        "total_score": total,
        "max_score": 34,
        "grade": grade,
        "direction": direction,
        "price": price,
        "breakdown": {
            "market_structure":  {"score": ms_score,   "max": 3,  "signals": ms_sigs},
            "killzone":          {"score": kz_score,   "max": 3,  "signals": kz_sigs},
            "liquidity":         {"score": liq_score,  "max": 3,  "signals": liq_sigs},
            "order_blocks":      {"score": ob_score,   "max": 3,  "signals": ob_sigs},
            "fvg":               {"score": fvg_score,  "max": 3,  "signals": fvg_sigs},
            "premium_discount":  {"score": pd_score,   "max": 2,  "signals": pd_sigs},
            "supply_demand":     {"score": sd_score,   "max": 2,  "signals": sd_sigs},
            "chart_patterns":    {"score": cp_score,   "max": 2,  "signals": cp_sigs},
            "harmonics":         {"score": harm_score, "max": 3,  "signals": harm_sigs},
            "candlestick":       {"score": cs_score,   "max": 2,  "signals": cs_sigs},
            "divergence":        {"score": div_score,  "max": 2,  "signals": div_sigs},
            "fibonacci":         {"score": fib_score,  "max": 2,  "signals": fib_sigs},
            "key_levels":        {"score": kl_score,   "max": 2,  "signals": kl_sigs},
            "trendlines":        {"score": tl_score,   "max": 2,  "signals": tl_sigs},
            "power_of_3":        {"score": po3_score,  "max": 2,  "signals": po3_sigs},
        }
    }
