from typing import List, Dict


def detect_swings(candles: List[Dict], n: int = 5) -> List[Dict]:
    """Detect swing highs and lows using N candles on each side."""
    swings = []
    length = len(candles)
    for i in range(n, length - n):
        window_highs = [candles[j]["high"] for j in range(i - n, i + n + 1) if j != i]
        window_lows = [candles[j]["low"] for j in range(i - n, i + n + 1) if j != i]
        if candles[i]["high"] > max(window_highs):
            swings.append({"index": i, "price": candles[i]["high"], "type": "high", "datetime": candles[i]["datetime"]})
        if candles[i]["low"] < min(window_lows):
            swings.append({"index": i, "price": candles[i]["low"], "type": "low", "datetime": candles[i]["datetime"]})
    swings.sort(key=lambda x: x["index"])
    return swings


def get_recent_swing_high(swings: List[Dict]) -> Dict:
    highs = [s for s in swings if s["type"] == "high"]
    return highs[-1] if highs else None


def get_recent_swing_low(swings: List[Dict]) -> Dict:
    lows = [s for s in swings if s["type"] == "low"]
    return lows[-1] if lows else None


def get_last_n_swings(swings: List[Dict], n: int = 10) -> List[Dict]:
    return swings[-n:] if len(swings) >= n else swings
