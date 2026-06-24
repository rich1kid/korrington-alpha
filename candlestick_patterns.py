from typing import List, Dict, Tuple, Optional


def _body(c): return abs(c["close"] - c["open"])
def _upper_wick(c): return c["high"] - max(c["open"], c["close"])
def _lower_wick(c): return min(c["open"], c["close"]) - c["low"]
def _is_bull(c): return c["close"] > c["open"]
def _is_bear(c): return c["close"] < c["open"]
def _range(c): return c["high"] - c["low"]


def detect_candlestick_patterns(candles: List[Dict]) -> List[Dict]:
    patterns = []
    for i in range(2, len(candles)):
        c0, c1, c2 = candles[i - 2], candles[i - 1], candles[i]
        b2, b1, b0 = _body(c2), _body(c1), _body(c0)
        uw2, lw2 = _upper_wick(c2), _lower_wick(c2)

        # Bullish Engulfing
        if _is_bear(c1) and _is_bull(c2) and c2["open"] < c1["close"] and c2["close"] > c1["open"]:
            patterns.append({"pattern": "bullish_engulfing", "direction": "bull", "strength": 3, "index": i})

        # Bearish Engulfing
        if _is_bull(c1) and _is_bear(c2) and c2["open"] > c1["close"] and c2["close"] < c1["open"]:
            patterns.append({"pattern": "bearish_engulfing", "direction": "bear", "strength": 3, "index": i})

        # Hammer
        if lw2 > b2 * 2 and uw2 < b2 * 0.5 and _range(c2) > 0:
            patterns.append({"pattern": "hammer", "direction": "bull", "strength": 2, "index": i})

        # Shooting Star
        if uw2 > b2 * 2 and lw2 < b2 * 0.5 and _range(c2) > 0:
            patterns.append({"pattern": "shooting_star", "direction": "bear", "strength": 2, "index": i})

        # Doji
        if b2 < _range(c2) * 0.1 and _range(c2) > 0:
            if lw2 > uw2 * 2:
                patterns.append({"pattern": "dragonfly_doji", "direction": "bull", "strength": 2, "index": i})
            elif uw2 > lw2 * 2:
                patterns.append({"pattern": "gravestone_doji", "direction": "bear", "strength": 2, "index": i})
            else:
                patterns.append({"pattern": "doji", "direction": "neutral", "strength": 1, "index": i})

        # Morning Star
        if _is_bear(c0) and b1 < b0 * 0.5 and _is_bull(c2) and c2["close"] > (c0["open"] + c0["close"]) / 2:
            patterns.append({"pattern": "morning_star", "direction": "bull", "strength": 3, "index": i})

        # Evening Star
        if _is_bull(c0) and b1 < b0 * 0.5 and _is_bear(c2) and c2["close"] < (c0["open"] + c0["close"]) / 2:
            patterns.append({"pattern": "evening_star", "direction": "bear", "strength": 3, "index": i})

        # Three White Soldiers
        if i >= 2:
            last3 = candles[i - 2:i + 1]
            if all(_is_bull(c) for c in last3) and all(last3[j]["close"] > last3[j - 1]["close"] for j in range(1, 3)):
                patterns.append({"pattern": "three_white_soldiers", "direction": "bull", "strength": 3, "index": i})

        # Three Black Crows
        if i >= 2:
            last3 = candles[i - 2:i + 1]
            if all(_is_bear(c) for c in last3) and all(last3[j]["close"] < last3[j - 1]["close"] for j in range(1, 3)):
                patterns.append({"pattern": "three_black_crows", "direction": "bear", "strength": 3, "index": i})

        # Bullish Harami
        if _is_bear(c1) and _is_bull(c2) and c2["open"] > c1["close"] and c2["close"] < c1["open"]:
            patterns.append({"pattern": "bullish_harami", "direction": "bull", "strength": 1, "index": i})

        # Bearish Harami
        if _is_bull(c1) and _is_bear(c2) and c2["open"] < c1["close"] and c2["close"] > c1["open"]:
            patterns.append({"pattern": "bearish_harami", "direction": "bear", "strength": 1, "index": i})

        # Tweezer Top
        if abs(c1["high"] - c2["high"]) / c2["high"] < 0.0005 and _is_bull(c1) and _is_bear(c2):
            patterns.append({"pattern": "tweezer_top", "direction": "bear", "strength": 2, "index": i})

        # Tweezer Bottom
        if abs(c1["low"] - c2["low"]) / c2["low"] < 0.0005 and _is_bear(c1) and _is_bull(c2):
            patterns.append({"pattern": "tweezer_bottom", "direction": "bull", "strength": 2, "index": i})

        # Marubozu
        if b2 > _range(c2) * 0.95:
            d = "bull" if _is_bull(c2) else "bear"
            patterns.append({"pattern": "marubozu", "direction": d, "strength": 2, "index": i})

    return patterns


def score_candlestick_patterns(candles: List[Dict], direction: str) -> Tuple[int, List[str]]:
    score = 0
    signals = []
    patterns = detect_candlestick_patterns(candles)
    recent = [p for p in patterns if p["index"] >= len(candles) - 3]
    expected_dir = "bull" if direction == "BUY" else "bear"
    for p in recent:
        if p["direction"] == expected_dir or p["direction"] == "neutral":
            score += 1
            signals.append(f"{p['pattern'].replace('_', ' ').title()} detected")
            if p["strength"] >= 3:
                score += 1
                signals.append(f"High-strength pattern (strength={p['strength']})")
            break
    return min(score, 2), signals
