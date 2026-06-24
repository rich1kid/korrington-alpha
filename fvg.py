from typing import List, Dict, Tuple


def detect_fvg(candles: List[Dict]) -> List[Dict]:
    fvgs = []
    for i in range(1, len(candles) - 1):
        prev, curr, next_ = candles[i - 1], candles[i], candles[i + 1]
        # Bullish FVG: gap between prev high and next low
        if next_["low"] > prev["high"]:
            fvgs.append({"type": "bullish_fvg", "top": next_["low"], "bottom": prev["high"],
                         "mid": (next_["low"] + prev["high"]) / 2,
                         "index": i, "datetime": curr["datetime"], "filled": False})
        # Bearish FVG: gap between next high and prev low
        if next_["high"] < prev["low"]:
            fvgs.append({"type": "bearish_fvg", "top": prev["low"], "bottom": next_["high"],
                         "mid": (prev["low"] + next_["high"]) / 2,
                         "index": i, "datetime": curr["datetime"], "filled": False})
    # Mark filled FVGs
    for fvg in fvgs:
        for j in range(fvg["index"] + 2, len(candles)):
            c = candles[j]
            if fvg["type"] == "bullish_fvg" and c["low"] <= fvg["top"]:
                fvg["filled"] = True
                break
            if fvg["type"] == "bearish_fvg" and c["high"] >= fvg["bottom"]:
                fvg["filled"] = True
                break
    return fvgs


def detect_inverse_fvg(fvgs: List[Dict], candles: List[Dict]) -> List[Dict]:
    """FVGs that get violated and flip role."""
    inverse = []
    for fvg in fvgs:
        if not fvg["filled"]:
            continue
        for j in range(fvg["index"] + 2, len(candles)):
            c = candles[j]
            if fvg["type"] == "bullish_fvg" and c["close"] < fvg["bottom"]:
                inverse.append({**fvg, "type": "inverse_bullish_fvg", "flipped": True})
                break
            if fvg["type"] == "bearish_fvg" and c["close"] > fvg["top"]:
                inverse.append({**fvg, "type": "inverse_bearish_fvg", "flipped": True})
                break
    return inverse


def get_consequent_encroachment(fvg: Dict) -> float:
    """50% level of FVG — most precise ICT entry."""
    return fvg["mid"]


def detect_volume_imbalance(candles: List[Dict]) -> List[Dict]:
    """Adjacent candle bodies that don't overlap."""
    imbalances = []
    for i in range(1, len(candles)):
        prev_body_top = max(candles[i - 1]["open"], candles[i - 1]["close"])
        prev_body_bot = min(candles[i - 1]["open"], candles[i - 1]["close"])
        curr_body_top = max(candles[i]["open"], candles[i]["close"])
        curr_body_bot = min(candles[i]["open"], candles[i]["close"])
        if curr_body_bot > prev_body_top:
            imbalances.append({"type": "bullish_vi", "top": curr_body_bot, "bottom": prev_body_top,
                               "datetime": candles[i]["datetime"]})
        if curr_body_top < prev_body_bot:
            imbalances.append({"type": "bearish_vi", "top": prev_body_bot, "bottom": curr_body_top,
                               "datetime": candles[i]["datetime"]})
    return imbalances


def is_price_in_fvg(price: float, fvgs: List[Dict], direction: str) -> Tuple[bool, Dict]:
    for fvg in fvgs:
        if fvg.get("filled"):
            continue
        if direction == "BUY" and fvg["type"] == "bullish_fvg":
            if fvg["bottom"] <= price <= fvg["top"]:
                return True, fvg
        if direction == "SELL" and fvg["type"] == "bearish_fvg":
            if fvg["bottom"] <= price <= fvg["top"]:
                return True, fvg
    return False, {}


def score_fvg(candles: List[Dict], price: float, direction: str) -> Tuple[int, List[str]]:
    score = 0
    signals = []
    fvgs = detect_fvg(candles)
    unfilled = [f for f in fvgs if not f["filled"]]
    in_fvg, matched = is_price_in_fvg(price, unfilled, direction)
    if in_fvg:
        score += 2
        signals.append(f"Price in {'bullish' if direction == 'BUY' else 'bearish'} FVG")
        ce = get_consequent_encroachment(matched)
        if abs(price - ce) / ce < 0.001:
            score += 1
            signals.append(f"At Consequent Encroachment (CE) {ce:.2f}")
    return min(score, 3), signals
