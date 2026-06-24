from typing import List, Dict, Tuple


def detect_rsi_divergence(candles: List[Dict], rsi_values: List[float]) -> List[Dict]:
    divergences = []
    if len(rsi_values) < 10 or len(candles) < 10:
        return divergences
    n = min(len(candles), len(rsi_values))
    prices = [c["close"] for c in candles[-n:]]
    rsis = rsi_values[-n:]

    for i in range(5, n - 1):
        # Regular Bullish: price makes lower low, RSI makes higher low
        if prices[i] < prices[i - 5] and rsis[i] > rsis[i - 5]:
            divergences.append({"type": "regular_bullish", "indicator": "RSI",
                                 "price_low": prices[i], "rsi_low": rsis[i], "index": i})
        # Regular Bearish: price makes higher high, RSI makes lower high
        if prices[i] > prices[i - 5] and rsis[i] < rsis[i - 5]:
            divergences.append({"type": "regular_bearish", "indicator": "RSI",
                                 "price_high": prices[i], "rsi_high": rsis[i], "index": i})
        # Hidden Bullish: price makes higher low, RSI makes lower low (trend continuation)
        if prices[i] > prices[i - 5] and rsis[i] < rsis[i - 5] and rsis[i] < 50:
            divergences.append({"type": "hidden_bullish", "indicator": "RSI",
                                 "index": i})
        # Hidden Bearish: price makes lower high, RSI makes higher high
        if prices[i] < prices[i - 5] and rsis[i] > rsis[i - 5] and rsis[i] > 50:
            divergences.append({"type": "hidden_bearish", "indicator": "RSI",
                                 "index": i})
    return divergences


def detect_macd_divergence(candles: List[Dict], macd_hist: List[float]) -> List[Dict]:
    divergences = []
    if len(macd_hist) < 10 or len(candles) < 10:
        return divergences
    n = min(len(candles), len(macd_hist))
    prices = [c["close"] for c in candles[-n:]]
    hist = macd_hist[-n:]

    for i in range(5, n - 1):
        # Regular Bullish divergence
        if prices[i] < prices[i - 5] and hist[i] > hist[i - 5] and hist[i] < 0:
            divergences.append({"type": "regular_bullish", "indicator": "MACD",
                                 "index": i})
        # Regular Bearish divergence
        if prices[i] > prices[i - 5] and hist[i] < hist[i - 5] and hist[i] > 0:
            divergences.append({"type": "regular_bearish", "indicator": "MACD",
                                 "index": i})
    return divergences


def classify_divergence(div: Dict) -> Dict:
    return {
        "direction": "bullish" if "bullish" in div["type"] else "bearish",
        "kind": "hidden" if "hidden" in div["type"] else "regular",
        "indicator": div.get("indicator", "unknown")
    }


def score_divergence(candles: List[Dict], rsi_values: List[float],
                     macd_hist: List[float], direction: str) -> Tuple[int, List[str]]:
    score = 0
    signals = []
    expected = "bullish" if direction == "BUY" else "bearish"

    rsi_divs = detect_rsi_divergence(candles, rsi_values)
    macd_divs = detect_macd_divergence(candles, macd_hist)
    all_divs = rsi_divs + macd_divs
    recent = [d for d in all_divs if d.get("index", 0) >= len(candles) - 8]

    for d in recent:
        c = classify_divergence(d)
        if c["direction"] == expected:
            score += 1
            signals.append(f"{c['kind'].title()} {c['direction']} divergence on {c['indicator']}")
            if c["kind"] == "regular":
                score += 1
                signals.append("Regular divergence — high confidence reversal signal")
            break

    return min(score, 2), signals
