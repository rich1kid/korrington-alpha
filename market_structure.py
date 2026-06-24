from typing import List, Dict, Tuple


def get_trend(swings: List[Dict]) -> str:
    if len(swings) < 4:
        return "ranging"
    highs = [s["price"] for s in swings if s["type"] == "high"][-3:]
    lows = [s["price"] for s in swings if s["type"] == "low"][-3:]
    if len(highs) < 2 or len(lows) < 2:
        return "ranging"
    hh = highs[-1] > highs[-2]
    hl = lows[-1] > lows[-2]
    lh = highs[-1] < highs[-2]
    ll = lows[-1] < lows[-2]
    if hh and hl:
        return "bullish"
    if lh and ll:
        return "bearish"
    return "ranging"


def detect_bos(swings: List[Dict], candles: List[Dict]) -> List[Dict]:
    """Break of Structure — price breaks last swing in trend direction."""
    signals = []
    highs = [s for s in swings if s["type"] == "high"]
    lows = [s for s in swings if s["type"] == "low"]
    trend = get_trend(swings)
    if trend == "bullish" and len(highs) >= 2:
        prev_high = highs[-2]["price"]
        if candles[-1]["close"] > prev_high:
            signals.append({"type": "BOS", "direction": "bullish", "level": prev_high, "datetime": candles[-1]["datetime"]})
    if trend == "bearish" and len(lows) >= 2:
        prev_low = lows[-2]["price"]
        if candles[-1]["close"] < prev_low:
            signals.append({"type": "BOS", "direction": "bearish", "level": prev_low, "datetime": candles[-1]["datetime"]})
    return signals


def detect_choch(swings: List[Dict], candles: List[Dict]) -> List[Dict]:
    """Change of Character — confirmed trend reversal."""
    signals = []
    trend = get_trend(swings)
    highs = [s for s in swings if s["type"] == "high"]
    lows = [s for s in swings if s["type"] == "low"]
    if trend == "bearish" and len(highs) >= 2:
        last_high = highs[-1]["price"]
        if candles[-1]["close"] > last_high:
            signals.append({"type": "ChoCh", "direction": "bullish", "level": last_high, "datetime": candles[-1]["datetime"]})
    if trend == "bullish" and len(lows) >= 2:
        last_low = lows[-1]["price"]
        if candles[-1]["close"] < last_low:
            signals.append({"type": "ChoCh", "direction": "bearish", "level": last_low, "datetime": candles[-1]["datetime"]})
    return signals


def detect_mss(swings: List[Dict], candles: List[Dict]) -> List[Dict]:
    """Market Structure Shift — first sign of reversal (wick-based)."""
    signals = []
    trend = get_trend(swings)
    if trend == "bullish" and len(swings) >= 2:
        last_low = [s for s in swings if s["type"] == "low"]
        if last_low and candles[-1]["low"] < last_low[-1]["price"]:
            signals.append({"type": "MSS", "direction": "bearish", "level": last_low[-1]["price"], "datetime": candles[-1]["datetime"]})
    if trend == "bearish" and len(swings) >= 2:
        last_high = [s for s in swings if s["type"] == "high"]
        if last_high and candles[-1]["high"] > last_high[-1]["price"]:
            signals.append({"type": "MSS", "direction": "bullish", "level": last_high[-1]["price"], "datetime": candles[-1]["datetime"]})
    return signals


def score_market_structure(swings: List[Dict], candles: List[Dict]) -> Tuple[int, List[str]]:
    score = 0
    signals = []
    trend = get_trend(swings)
    if trend in ("bullish", "bearish"):
        score += 1
        signals.append(f"Trend: {trend}")
    bos = detect_bos(swings, candles)
    if bos:
        score += 1
        signals.append(f"BOS confirmed {bos[0]['direction']}")
    choch = detect_choch(swings, candles)
    mss = detect_mss(swings, candles)
    if choch:
        score += 1
        signals.append(f"ChoCh detected {choch[0]['direction']}")
    elif mss:
        score += 1
        signals.append(f"MSS detected {mss[0]['direction']}")
    return min(score, 3), signals
