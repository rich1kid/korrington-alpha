from typing import List, Dict, Tuple


def detect_sd_zones(candles: List[Dict], min_impulse: float = 0.003) -> List[Dict]:
    """Detect consolidation before explosive impulse = S&D zone."""
    zones = []
    i = 5
    while i < len(candles) - 3:
        # Look for consolidation: tight range over N candles
        window = candles[i - 5:i]
        highs = [c["high"] for c in window]
        lows = [c["low"] for c in window]
        consol_range = max(highs) - min(lows)
        avg_price = sum(c["close"] for c in window) / len(window)
        if avg_price == 0:
            i += 1
            continue
        rel_range = consol_range / avg_price
        # Tight consolidation
        if rel_range < 0.003:
            # Check for impulse after consolidation
            impulse_candle = candles[i]
            impulse = abs(impulse_candle["close"] - impulse_candle["open"]) / impulse_candle["open"]
            if impulse > min_impulse:
                zone_type = "demand" if impulse_candle["close"] > impulse_candle["open"] else "supply"
                zones.append({
                    "type": zone_type,
                    "high": max(highs),
                    "low": min(lows),
                    "mid": (max(highs) + min(lows)) / 2,
                    "datetime": window[-1]["datetime"],
                    "strength": impulse,
                    "tested": False
                })
                i += 3
                continue
        i += 1
    # Mark tested zones
    for zone in zones:
        for c in candles:
            if zone["type"] == "demand" and c["low"] <= zone["high"] and c["close"] >= zone["low"]:
                zone["tested"] = True
                break
            if zone["type"] == "supply" and c["high"] >= zone["low"] and c["close"] <= zone["high"]:
                zone["tested"] = True
                break
    return zones


def classify_zone(zone: Dict) -> str:
    return zone.get("type", "unknown")


def is_price_in_zone(price: float, zones: List[Dict], direction: str) -> Tuple[bool, Dict]:
    for zone in zones:
        if direction == "BUY" and zone["type"] == "demand":
            if zone["low"] <= price <= zone["high"]:
                return True, zone
        if direction == "SELL" and zone["type"] == "supply":
            if zone["low"] <= price <= zone["high"]:
                return True, zone
    return False, {}


def score_supply_demand(candles: List[Dict], price: float, direction: str) -> Tuple[int, List[str]]:
    score = 0
    signals = []
    zones = detect_sd_zones(candles)
    in_zone, matched = is_price_in_zone(price, zones, direction)
    if in_zone:
        score += 2
        signals.append(f"Price in {matched['type']} zone ({matched['low']:.2f}–{matched['high']:.2f})")
        if not matched.get("tested"):
            score += 0  # Fresh untested zone is already counted
            signals.append("Zone untested — fresh")
    return min(score, 2), signals
