from typing import List, Dict, Tuple


def detect_order_blocks(candles: List[Dict], swings: List[Dict]) -> List[Dict]:
    obs = []
    for i in range(1, len(candles) - 1):
        c = candles[i]
        next_c = candles[i + 1]
        # Bullish OB: last bearish candle before bullish impulse
        if c["close"] < c["open"] and next_c["close"] > next_c["open"]:
            impulse = (next_c["close"] - next_c["open"]) / next_c["open"]
            if impulse > 0.001:
                obs.append({"type": "bullish_ob", "high": c["high"], "low": c["low"],
                            "open": c["open"], "close": c["close"],
                            "index": i, "datetime": c["datetime"], "mitigated": False})
        # Bearish OB: last bullish candle before bearish impulse
        if c["close"] > c["open"] and next_c["close"] < next_c["open"]:
            impulse = (next_c["open"] - next_c["close"]) / next_c["open"]
            if impulse > 0.001:
                obs.append({"type": "bearish_ob", "high": c["high"], "low": c["low"],
                            "open": c["open"], "close": c["close"],
                            "index": i, "datetime": c["datetime"], "mitigated": False})
    # Mark mitigated OBs
    for ob in obs:
        for j in range(ob["index"] + 2, len(candles)):
            c = candles[j]
            if ob["type"] == "bullish_ob" and c["low"] <= ob["high"] and c["close"] >= ob["low"]:
                ob["mitigated"] = True
                break
            if ob["type"] == "bearish_ob" and c["high"] >= ob["low"] and c["close"] <= ob["high"]:
                ob["mitigated"] = True
                break
    return obs


def detect_breaker_blocks(obs: List[Dict], candles: List[Dict]) -> List[Dict]:
    """Failed OBs that price broke through — now act as opposite level."""
    breakers = []
    for ob in obs:
        if not ob["mitigated"]:
            continue
        for j in range(ob["index"] + 2, len(candles)):
            c = candles[j]
            if ob["type"] == "bullish_ob" and c["close"] < ob["low"]:
                breakers.append({**ob, "type": "bearish_breaker", "flipped": True})
                break
            if ob["type"] == "bearish_ob" and c["close"] > ob["high"]:
                breakers.append({**ob, "type": "bullish_breaker", "flipped": True})
                break
    return breakers


def detect_mitigation_blocks(obs: List[Dict]) -> List[Dict]:
    return [ob for ob in obs if ob["mitigated"]]


def detect_rejection_blocks(candles: List[Dict]) -> List[Dict]:
    """Candles with large wicks showing institutional rejection."""
    rejections = []
    for c in candles:
        body = abs(c["close"] - c["open"])
        upper_wick = c["high"] - max(c["open"], c["close"])
        lower_wick = min(c["open"], c["close"]) - c["low"]
        if body > 0 and upper_wick > body * 2:
            rejections.append({"type": "bearish_rejection", "level": c["high"], "datetime": c["datetime"]})
        if body > 0 and lower_wick > body * 2:
            rejections.append({"type": "bullish_rejection", "level": c["low"], "datetime": c["datetime"]})
    return rejections


def detect_propulsion_blocks(candles: List[Dict], trend: str) -> List[Dict]:
    """Continuation OBs within a trend."""
    props = []
    for i in range(1, len(candles) - 1):
        c = candles[i]
        next_c = candles[i + 1]
        if trend == "bullish" and c["close"] < c["open"]:
            if next_c["close"] > c["high"]:
                props.append({"type": "bullish_propulsion", "high": c["high"], "low": c["low"],
                              "datetime": c["datetime"], "index": i})
        if trend == "bearish" and c["close"] > c["open"]:
            if next_c["close"] < c["low"]:
                props.append({"type": "bearish_propulsion", "high": c["high"], "low": c["low"],
                              "datetime": c["datetime"], "index": i})
    return props


def is_price_in_ob(price: float, obs: List[Dict], direction: str) -> bool:
    for ob in obs:
        if ob.get("mitigated"):
            continue
        if direction == "BUY" and ob["type"] == "bullish_ob":
            if ob["low"] <= price <= ob["high"]:
                return True
        if direction == "SELL" and ob["type"] == "bearish_ob":
            if ob["low"] <= price <= ob["high"]:
                return True
    return False


def score_order_blocks(candles: List[Dict], swings: List[Dict], price: float, direction: str) -> Tuple[int, List[str]]:
    score = 0
    signals = []
    obs = detect_order_blocks(candles, swings)
    breakers = detect_breaker_blocks(obs, candles)
    unmitigated = [ob for ob in obs if not ob["mitigated"]]
    if is_price_in_ob(price, unmitigated, direction):
        score += 2
        signals.append(f"Price in unmitigated {'bullish' if direction == 'BUY' else 'bearish'} OB")
    if breakers:
        score += 1
        signals.append(f"Breaker block nearby ({len(breakers)} detected)")
    return min(score, 3), signals
