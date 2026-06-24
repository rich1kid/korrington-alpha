from typing import List, Dict, Tuple, Optional
import numpy as np


def _find_peaks_troughs(candles: List[Dict], n: int = 3):
    peaks, troughs = [], []
    for i in range(n, len(candles) - n):
        win_h = [candles[j]["high"] for j in range(i - n, i + n + 1) if j != i]
        win_l = [candles[j]["low"] for j in range(i - n, i + n + 1) if j != i]
        if candles[i]["high"] > max(win_h):
            peaks.append((i, candles[i]["high"]))
        if candles[i]["low"] < min(win_l):
            troughs.append((i, candles[i]["low"]))
    return peaks, troughs


def detect_chart_patterns(candles: List[Dict]) -> List[Dict]:
    patterns = []
    peaks, troughs = _find_peaks_troughs(candles)

    # Head and Shoulders
    if len(peaks) >= 3:
        for i in range(len(peaks) - 2):
            l, h, r = peaks[i], peaks[i + 1], peaks[i + 2]
            if h[1] > l[1] and h[1] > r[1] and abs(l[1] - r[1]) / h[1] < 0.02:
                neckline = min(l[1], r[1]) * 0.995
                target = neckline - (h[1] - neckline)
                patterns.append({"pattern": "head_and_shoulders", "direction": "bear",
                                  "target": target, "invalidation": h[1] * 1.001,
                                  "index": r[0], "datetime": candles[r[0]]["datetime"]})

    # Inverse Head and Shoulders
    if len(troughs) >= 3:
        for i in range(len(troughs) - 2):
            l, h, r = troughs[i], troughs[i + 1], troughs[i + 2]
            if h[1] < l[1] and h[1] < r[1] and abs(l[1] - r[1]) / h[1] < 0.02:
                neckline = max(l[1], r[1]) * 1.005
                target = neckline + (neckline - h[1])
                patterns.append({"pattern": "inverse_head_and_shoulders", "direction": "bull",
                                  "target": target, "invalidation": h[1] * 0.999,
                                  "index": r[0], "datetime": candles[r[0]]["datetime"]})

    # Double Top
    if len(peaks) >= 2:
        p1, p2 = peaks[-2], peaks[-1]
        if abs(p1[1] - p2[1]) / p1[1] < 0.005:
            valley = min(c["low"] for c in candles[p1[0]:p2[0] + 1])
            target = valley - (p1[1] - valley)
            patterns.append({"pattern": "double_top", "direction": "bear",
                              "target": target, "invalidation": max(p1[1], p2[1]) * 1.001,
                              "index": p2[0], "datetime": candles[p2[0]]["datetime"]})

    # Double Bottom
    if len(troughs) >= 2:
        t1, t2 = troughs[-2], troughs[-1]
        if abs(t1[1] - t2[1]) / t1[1] < 0.005:
            peak = max(c["high"] for c in candles[t1[0]:t2[0] + 1])
            target = peak + (peak - t1[1])
            patterns.append({"pattern": "double_bottom", "direction": "bull",
                              "target": target, "invalidation": min(t1[1], t2[1]) * 0.999,
                              "index": t2[0], "datetime": candles[t2[0]]["datetime"]})

    # Triple Top
    if len(peaks) >= 3:
        p1, p2, p3 = peaks[-3], peaks[-2], peaks[-1]
        if abs(p1[1] - p2[1]) / p1[1] < 0.008 and abs(p2[1] - p3[1]) / p2[1] < 0.008:
            valley = min(c["low"] for c in candles[p1[0]:p3[0] + 1])
            target = valley - (p1[1] - valley)
            patterns.append({"pattern": "triple_top", "direction": "bear",
                              "target": target, "invalidation": max(p1[1], p3[1]) * 1.001,
                              "index": p3[0], "datetime": candles[p3[0]]["datetime"]})

    # Triple Bottom
    if len(troughs) >= 3:
        t1, t2, t3 = troughs[-3], troughs[-2], troughs[-1]
        if abs(t1[1] - t2[1]) / t1[1] < 0.008 and abs(t2[1] - t3[1]) / t2[1] < 0.008:
            peak = max(c["high"] for c in candles[t1[0]:t3[0] + 1])
            target = peak + (peak - t1[1])
            patterns.append({"pattern": "triple_bottom", "direction": "bull",
                              "target": target, "invalidation": min(t1[1], t3[1]) * 0.999,
                              "index": t3[0], "datetime": candles[t3[0]]["datetime"]})

    # Rising Wedge (bearish)
    if len(peaks) >= 2 and len(troughs) >= 2:
        rh = peaks[-1][1] > peaks[-2][1]
        rl = troughs[-1][1] > troughs[-2][1]
        if rh and rl and (peaks[-1][1] - peaks[-2][1]) < (troughs[-1][1] - troughs[-2][1]):
            patterns.append({"pattern": "rising_wedge", "direction": "bear",
                              "target": troughs[-2][1], "invalidation": peaks[-1][1] * 1.001,
                              "index": len(candles) - 1, "datetime": candles[-1]["datetime"]})

    # Falling Wedge (bullish)
        if not rh and not rl and abs(peaks[-1][1] - peaks[-2][1]) < abs(troughs[-1][1] - troughs[-2][1]):
            patterns.append({"pattern": "falling_wedge", "direction": "bull",
                              "target": peaks[-2][1], "invalidation": troughs[-1][1] * 0.999,
                              "index": len(candles) - 1, "datetime": candles[-1]["datetime"]})

    # Bull Flag
    if len(peaks) >= 1 and len(troughs) >= 1:
        recent_candles = candles[-15:]
        impulse_start = 0
        max_up = 0
        for j in range(1, len(recent_candles)):
            move = recent_candles[j]["close"] - recent_candles[impulse_start]["close"]
            if move > max_up:
                max_up = move
        if max_up / recent_candles[0]["close"] > 0.005:
            last5 = candles[-5:]
            flag_highs = [c["high"] for c in last5]
            flag_lows = [c["low"] for c in last5]
            if max(flag_highs) - min(flag_highs) < max_up * 0.4:
                patterns.append({"pattern": "bull_flag", "direction": "bull",
                                  "target": candles[-1]["close"] + max_up,
                                  "invalidation": min(flag_lows) * 0.999,
                                  "index": len(candles) - 1, "datetime": candles[-1]["datetime"]})

    # Bear Flag
    if len(candles) >= 15:
        recent_candles = candles[-15:]
        max_down = 0
        for j in range(1, len(recent_candles)):
            move = recent_candles[0]["close"] - recent_candles[j]["close"]
            if move > max_down:
                max_down = move
        if max_down / recent_candles[0]["close"] > 0.005:
            last5 = candles[-5:]
            flag_highs = [c["high"] for c in last5]
            if max(flag_highs) - min([c["low"] for c in last5]) < max_down * 0.4:
                patterns.append({"pattern": "bear_flag", "direction": "bear",
                                  "target": candles[-1]["close"] - max_down,
                                  "invalidation": max(flag_highs) * 1.001,
                                  "index": len(candles) - 1, "datetime": candles[-1]["datetime"]})

    # Ascending Triangle
    if len(peaks) >= 2 and len(troughs) >= 2:
        flat_top = abs(peaks[-1][1] - peaks[-2][1]) / peaks[-1][1] < 0.003
        rising_bot = troughs[-1][1] > troughs[-2][1]
        if flat_top and rising_bot:
            patterns.append({"pattern": "ascending_triangle", "direction": "bull",
                              "target": peaks[-1][1] + (peaks[-1][1] - troughs[-1][1]),
                              "invalidation": troughs[-1][1] * 0.999,
                              "index": len(candles) - 1, "datetime": candles[-1]["datetime"]})

    # Descending Triangle
        flat_bot = abs(troughs[-1][1] - troughs[-2][1]) / troughs[-1][1] < 0.003
        falling_top = peaks[-1][1] < peaks[-2][1]
        if flat_bot and falling_top:
            patterns.append({"pattern": "descending_triangle", "direction": "bear",
                              "target": troughs[-1][1] - (peaks[-1][1] - troughs[-1][1]),
                              "invalidation": peaks[-1][1] * 1.001,
                              "index": len(candles) - 1, "datetime": candles[-1]["datetime"]})

    # Cup and Handle (simplified)
    if len(troughs) >= 1 and len(candles) >= 30:
        cup_bottom = troughs[-1]
        if len(peaks) >= 2:
            left_rim = peaks[-2][1]
            right_rim = peaks[-1][1]
            if abs(left_rim - right_rim) / left_rim < 0.03 and cup_bottom[1] < left_rim * 0.95:
                target = right_rim + (right_rim - cup_bottom[1]) * 0.5
                patterns.append({"pattern": "cup_and_handle", "direction": "bull",
                                  "target": target, "invalidation": cup_bottom[1] * 0.999,
                                  "index": len(candles) - 1, "datetime": candles[-1]["datetime"]})

    # Broadening Formation (Megaphone)
    if len(peaks) >= 2 and len(troughs) >= 2:
        expanding_highs = peaks[-1][1] > peaks[-2][1]
        expanding_lows = troughs[-1][1] < troughs[-2][1]
        if expanding_highs and expanding_lows:
            patterns.append({"pattern": "broadening_formation", "direction": "bear",
                              "target": troughs[-1][1] - (peaks[-1][1] - troughs[-1][1]) * 0.5,
                              "invalidation": peaks[-1][1] * 1.001,
                              "index": len(candles) - 1, "datetime": candles[-1]["datetime"]})

    # Rectangle
    if len(peaks) >= 2 and len(troughs) >= 2:
        flat_top = abs(peaks[-1][1] - peaks[-2][1]) / peaks[-1][1] < 0.003
        flat_bot = abs(troughs[-1][1] - troughs[-2][1]) / troughs[-1][1] < 0.003
        if flat_top and flat_bot:
            patterns.append({"pattern": "rectangle", "direction": "neutral",
                              "target": None, "invalidation": None,
                              "index": len(candles) - 1, "datetime": candles[-1]["datetime"]})

    return patterns


def score_chart_patterns(candles: List[Dict], direction: str) -> Tuple[int, List[str]]:
    score = 0
    signals = []
    try:
        patterns = detect_chart_patterns(candles)
    except Exception:
        return 0, []
    expected_dir = "bull" if direction == "BUY" else "bear"
    recent = [p for p in patterns if p.get("index", 0) >= len(candles) - 10]
    for p in recent:
        if p["direction"] == expected_dir or p["direction"] == "neutral":
            score += 2
            signals.append(f"{p['pattern'].replace('_', ' ').title()} detected")
            if p.get("target"):
                signals.append(f"  Target: {p['target']:.2f}")
            break
    return min(score, 2), signals
