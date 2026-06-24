from typing import List, Dict, Tuple
import numpy as np


def detect_trendlines(swings: List[Dict], min_touches: int = 3) -> List[Dict]:
    """Fit trendlines through swing points requiring min_touches."""
    trendlines = []
    highs = [s for s in swings if s["type"] == "high"]
    lows = [s for s in swings if s["type"] == "low"]

    def fit_line(points):
        if len(points) < 2:
            return None
        xs = np.array([p["index"] for p in points], dtype=float)
        ys = np.array([p["price"] for p in points], dtype=float)
        coeffs = np.polyfit(xs, ys, 1)
        slope, intercept = coeffs[0], coeffs[1]
        residuals = ys - (slope * xs + intercept)
        r2 = 1 - np.var(residuals) / np.var(ys) if np.var(ys) > 0 else 0
        return {"slope": slope, "intercept": intercept, "r2": r2, "points": points}

    # Resistance trendline from highs
    if len(highs) >= min_touches:
        line = fit_line(highs[-min_touches:])
        if line and line["r2"] > 0.8:
            trendlines.append({**line, "type": "resistance", "swing_type": "high"})

    # Support trendline from lows
    if len(lows) >= min_touches:
        line = fit_line(lows[-min_touches:])
        if line and line["r2"] > 0.8:
            trendlines.append({**line, "type": "support", "swing_type": "low"})

    return trendlines


def get_trendline_price(tl: Dict, index: int) -> float:
    return tl["slope"] * index + tl["intercept"]


def is_price_near_trendline(price: float, trendlines: List[Dict], current_index: int, tolerance: float = 0.003) -> Tuple[bool, str]:
    for tl in trendlines:
        tl_price = get_trendline_price(tl, current_index)
        if tl_price > 0 and abs(price - tl_price) / tl_price < tolerance:
            return True, tl["type"]
    return False, ""


def classify_trendline(tl: Dict) -> str:
    if tl["slope"] > 0:
        return "ascending"
    if tl["slope"] < 0:
        return "descending"
    return "horizontal"


def score_trendlines(swings: List[Dict], price: float, direction: str) -> Tuple[int, List[str]]:
    score = 0
    signals = []
    tls = detect_trendlines(swings)
    if not swings:
        return 0, []
    current_index = swings[-1]["index"] + 1
    near, tl_type = is_price_near_trendline(price, tls, current_index)
    if near:
        score += 2
        signals.append(f"Price near {tl_type} trendline")
    if tls:
        score += 1
        for tl in tls:
            signals.append(f"{classify_trendline(tl).capitalize()} {tl['type']} trendline (R²={tl['r2']:.2f})")
    return min(score, 2), signals
