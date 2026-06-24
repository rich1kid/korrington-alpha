from typing import List, Dict, Tuple


def detect_equal_highs(candles: List[Dict], tolerance: float = 0.0003) -> List[Dict]:
    """Clusters of similar highs = Buy Side Liquidity."""
    eqh = []
    highs = [(i, c["high"]) for i, c in enumerate(candles)]
    for i in range(len(highs)):
        cluster = [highs[j] for j in range(len(highs)) if abs(highs[j][1] - highs[i][1]) / highs[i][1] < tolerance and j != i]
        if len(cluster) >= 2:
            level = highs[i][1]
            if not any(abs(e["level"] - level) / level < tolerance for e in eqh):
                eqh.append({"type": "BSL", "level": level, "count": len(cluster) + 1,
                            "datetime": candles[i]["datetime"]})
    return eqh


def detect_equal_lows(candles: List[Dict], tolerance: float = 0.0003) -> List[Dict]:
    """Clusters of similar lows = Sell Side Liquidity."""
    eql = []
    lows = [(i, c["low"]) for i, c in enumerate(candles)]
    for i in range(len(lows)):
        cluster = [lows[j] for j in range(len(lows)) if abs(lows[j][1] - lows[i][1]) / lows[i][1] < tolerance and j != i]
        if len(cluster) >= 2:
            level = lows[i][1]
            if not any(abs(e["level"] - level) / level < tolerance for e in eql):
                eql.append({"type": "SSL", "level": level, "count": len(cluster) + 1,
                            "datetime": candles[i]["datetime"]})
    return eql


def detect_liquidity_sweep(candles: List[Dict], levels: List[Dict]) -> List[Dict]:
    """Price spikes through BSL/SSL then reverses — stop hunt detected."""
    sweeps = []
    for level in levels:
        lv = level["level"]
        ltype = level["type"]
        for i in range(1, len(candles)):
            c = candles[i]
            prev = candles[i - 1]
            if ltype == "BSL":
                if c["high"] > lv and c["close"] < lv and prev["high"] <= lv:
                    sweeps.append({"type": "BSL_sweep", "level": lv, "datetime": c["datetime"],
                                   "spike_high": c["high"]})
            if ltype == "SSL":
                if c["low"] < lv and c["close"] > lv and prev["low"] >= lv:
                    sweeps.append({"type": "SSL_sweep", "level": lv, "datetime": c["datetime"],
                                   "spike_low": c["low"]})
    return sweeps


def detect_inducement(candles: List[Dict], swings: List[Dict]) -> List[Dict]:
    """Engineered liquidity — minor swing that traps retail before real move."""
    inducements = []
    for i in range(2, len(swings) - 1):
        s = swings[i]
        prev = swings[i - 1]
        next_ = swings[i + 1]
        if s["type"] == "high" and prev["type"] == "high" and next_["type"] == "high":
            if prev["price"] > s["price"] < next_["price"]:
                inducements.append({"type": "inducement_high", "level": s["price"],
                                    "datetime": s["datetime"]})
        if s["type"] == "low" and prev["type"] == "low" and next_["type"] == "low":
            if prev["price"] < s["price"] > next_["price"]:
                inducements.append({"type": "inducement_low", "level": s["price"],
                                    "datetime": s["datetime"]})
    return inducements


def score_liquidity(candles: List[Dict], swings: List[Dict], price: float, direction: str) -> Tuple[int, List[str]]:
    score = 0
    signals = []
    bsl = detect_equal_highs(candles)
    ssl = detect_equal_lows(candles)
    all_levels = bsl + ssl
    sweeps = detect_liquidity_sweep(candles, all_levels)
    recent_sweeps = sweeps[-5:] if sweeps else []
    # SSL swept = bullish setup
    if direction == "BUY":
        ssl_sweeps = [s for s in recent_sweeps if s["type"] == "SSL_sweep"]
        if ssl_sweeps:
            score += 2
            signals.append(f"SSL swept at {ssl_sweeps[-1]['level']:.2f}")
        if ssl:
            score += 1
            signals.append(f"SSL pool nearby at {ssl[-1]['level']:.2f}")
    if direction == "SELL":
        bsl_sweeps = [s for s in recent_sweeps if s["type"] == "BSL_sweep"]
        if bsl_sweeps:
            score += 2
            signals.append(f"BSL swept at {bsl_sweeps[-1]['level']:.2f}")
        if bsl:
            score += 1
            signals.append(f"BSL pool nearby at {bsl[-1]['level']:.2f}")
    inducements = detect_inducement(candles, swings)
    if inducements:
        score += 1
        signals.append("Inducement pattern detected")
    return min(score, 3), signals
